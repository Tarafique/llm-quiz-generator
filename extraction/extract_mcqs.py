import fitz  # PyMuPDF
from llama_cpp import Llama
import os
import re

# Dynamically resolve model path
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
MODEL_PATH = os.path.join(ROOT_DIR, 'models', 'mistral-7b-instruct-v0.1.Q4_K_M_2.gguf')

# Initialize Llama with optimized settings
llm = Llama(
    model_path=MODEL_PATH,
    n_ctx=2048,
    n_gpu_layers=0,             # CPU only
    n_threads=os.cpu_count(),   # Use all cores
    use_mmap=True,              # Enable memory mapping
    use_mlock=False             # Disable mlock (for compatibility)
)

def extract_text_from_pdf(pdf_path):
    text = ""
    with fitz.open(pdf_path) as doc:
        for page in doc:
            text += page.get_text()
    return text

def clean_text_for_questions(raw_text):
    question_blocks = re.findall(
        r"\n?\d{1,2}[\.\)]\s+(.*?)(?=\n\d{1,2}[\.\)]|$)",
        raw_text,
        re.DOTALL
    )
    return question_blocks[:5]

def generate_mcqs_from_block(block_text):
    block_text = block_text.strip()
    if len(block_text) > 1000:
        block_text = block_text[:1000] + "..."

    prompt = f"""
You are a helpful educational assistant. Based on the text below, generate ONE multiple-choice question with 4 options (A–D), and tag it with a subject and difficulty level.

Text:
\"\"\"{block_text}\"\"\"

Return result in this exact JSON format:
{{
  "question": "...",
  "options": {{
    "A": "...",
    "B": "...",
    "C": "...",
    "D": "..."
  }},
  "correct_option": "B",
  "subject": "Biology",
  "difficulty": "Easy"
}}
"""
    try:
        response = llm.create_completion(
            prompt=prompt,
            max_tokens=300,
            temperature=0.4,
            stop=["\n\n"]
        )
        return response['choices'][0]['text'].strip()
    except Exception as e:
        return f"❌ Error generating MCQ: {e}"
