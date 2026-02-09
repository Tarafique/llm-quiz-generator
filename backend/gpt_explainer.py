from llama_cpp import Llama
import os

# ✅ Resolve absolute path to the GGUF model file
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
MODEL_PATH = os.getenv("LLAMA_MODEL_PATH") or os.path.join(
    PROJECT_ROOT, "models", "mistral-7b-instruct-v0.1.Q4_K_M_2.gguf"
)

# ✅ Load the LLaMA model
llm = Llama(model_path=MODEL_PATH, n_ctx=2048, n_gpu_layers=0)

# ✅ Generate explanation using local LLM
def generate_explanation(question: str, correct_option: str) -> str:
    prompt = f"""
You are a helpful educational assistant.

Please explain why the correct answer to the following question is option {correct_option}:

Question:
\"\"\"
{question}
\"\"\"

Explain clearly and concisely in 3-5 sentences.
"""

    try:
        response = llm.create_completion(
            prompt=prompt,
            max_tokens=300,
            temperature=0.5,
            stop=["\n\n"]
        )
        return response["choices"][0]["text"].strip()
    
    except Exception as e:
        return f"❌ Error generating explanation: {e}"
