import sys
import os
import json

# ✅ Add root path for imports
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel

# ✅ Local modules
from database import create_tables, get_sample_mcqs, insert_mcq
from gpt_explainer import generate_explanation
from extraction.extract_mcqs import (
    extract_text_from_pdf,
    clean_text_for_questions,
    generate_mcqs_from_block,
)
from chatbot.bot import handle_message  # ✅ Chatbot logic

# ✅ Initialize FastAPI app
app = FastAPI()

# ✅ Allow frontend access via CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ✅ Create tables on startup
@app.on_event("startup")
def startup_event():
    create_tables()

# -------------------------
# ✅ ROUTES
# -------------------------

@app.get("/")
def home():
    return {"message": "AI Quiz Generator API is running!"}

@app.get("/mcqs")
def read_mcqs():
    return get_sample_mcqs()

class ExplanationRequest(BaseModel):
    question: str
    correct_option: str

@app.post("/generate-explanation")
def get_explanation(request: ExplanationRequest):
    explanation = generate_explanation(request.question, request.correct_option)
    return {"explanation": explanation}

@app.get("/extract-mcqs")
def extract_and_save_mcqs():
    try:
        pdf_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'data', 'sample_paper.pdf'))
        full_text = extract_text_from_pdf(pdf_path)
        question_blocks = clean_text_for_questions(full_text)

        saved, failed = [], []

        for block in question_blocks:
            try:
                response = generate_mcqs_from_block(block)
                parsed = json.loads(response)

                question = parsed["question"]
                options = parsed["options"]
                correct = parsed["correct_option"].strip().upper()
                subject = parsed.get("subject", "General")
                difficulty = parsed.get("difficulty", "Medium")

                if correct not in options:
                    raise ValueError(f"Correct option '{correct}' not in options")

                insert_mcq(
                    question=question,
                    option_a=options["A"],
                    option_b=options["B"],
                    option_c=options["C"],
                    option_d=options["D"],
                    correct_option=correct,
                    subject=subject,
                    difficulty=difficulty
                )
                saved.append(question)
            except Exception as e:
                failed.append(f"{block[:60]}... → {str(e)}")

        return {"saved": saved, "failed": failed}

    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

# -------------------------
# ✅ Chatbot interaction
# -------------------------
class ChatRequest(BaseModel):
    message: str

@app.post("/chat")
def chat_with_bot(req: ChatRequest):
    reply = handle_message(req.message)
    return {"reply": reply}
