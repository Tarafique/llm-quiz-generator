import sys
import os
import re

# ✅ Add project root path so backend modules can be imported
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.append(ROOT_DIR)

# ✅ Import from backend
from backend.database import get_sample_mcqs
from backend.gpt_explainer import generate_explanation

# ------------------------
# Extract question number
# ------------------------
def extract_question_number(message: str):
    match = re.search(r"question\s+(\d+)", message.lower())
    if match:
        return int(match.group(1))
    return None

# ------------------------
# Simple intent classifier
# ------------------------
def classify_intent(message: str):
    msg = message.lower()
    if "explain" in msg:
        return "explanation"
    elif "answer" in msg:
        return "answer"
    elif "question" in msg:
        return "question"
    return "unknown"

# ------------------------
# Main chatbot logic
# ------------------------
def handle_message(message: str):
    intent = classify_intent(message)
    q_num = extract_question_number(message)
    mcqs = get_sample_mcqs()

    # 🛑 Handle invalid or missing question number
    if q_num is None or q_num < 1 or q_num > len(mcqs):
        return "❗ Please specify a valid question number like: 'Explain question 2'."

    mcq = mcqs[q_num - 1]

    if intent == "answer":
        return f"✅ The correct answer to Question {q_num} is option {mcq['correct_option']}: {mcq['options'][mcq['correct_option']]}."

    elif intent == "explanation":
        explanation = mcq.get("explanation")
        if not explanation:
            try:
                explanation = generate_explanation(mcq['question'], mcq['correct_option'])
            except Exception as e:
                return f"⚠️ Could not generate explanation: {str(e)}"
        return f"🧠 Explanation for Question {q_num}:\n\n{explanation}"

    elif intent == "question":
        options = "\n".join([f"{opt}) {text}" for opt, text in mcq["options"].items()])
        return f"❓ Question {q_num}:\n{mcq['question']}\n\n{options}"

    return "🤖 I can help explain, answer, or show a question. Try:\n• 'Explain question 2'\n• 'What is the answer to question 1?'"
