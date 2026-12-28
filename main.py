from typing import Dict

import uvicorn

from fastapi import FastAPI
from pydantic import BaseModel


app = FastAPI(title="Quiz API")

# 10 MCQs (4 options each)
QUESTIONS = [
    {
        "id": 1,
        "question": "Which method is used to reverse a list in Python?",
        "options": {"a": "flip()", "b": "reverse()", "c": "invert()", "d": "back()"},
        "answer": "b"
    },
    {
        "id": 2,
        "question": "Which Python library does FastAPI use for data validation?",
        "options": {"a": "Pydantic", "b": "NumPy", "c": "Pandas", "d": "Tkinter"},
        "answer": "a"
    },
    {
        "id": 3,
        "question": "What type should Python dictionary keys generally be?",
        "options": {"a": "Mutable", "b": "Immutable", "c": "Integers only", "d": "Lists only"},
        "answer": "b"
    },
    {
        "id": 4,
        "question": "Which HTTP method is used to fetch data?",
        "options": {"a": "POST", "b": "DELETE", "c": "GET", "d": "PUT"},
        "answer": "c"
    },
    {
        "id": 5,
        "question": "Which keyword is used to define a function in Python?",
        "options": {"a": "func", "b": "function", "c": "define", "d": "def"},
        "answer": "d"
    },
    {
        "id": 6,
        "question": "Which library is included with Python for building GUIs?",
        "options": {"a": "Tkinter", "b": "Streamlit", "c": "Flask", "d": "FastAPI"},
        "answer": "a"
    },
    {
        "id": 7,
        "question": "Which symbol starts a comment in Python?",
        "options": {"a": "//", "b": "/*", "c": "#", "d": "--"},
        "answer": "c"
    },
    {
        "id": 8,
        "question": "Which HTTP status code indicates successful creation in a REST API?",
        "options": {"a": "200", "b": "201", "c": "404", "d": "500"},
        "answer": "b"
    },
    {
        "id": 9,
        "question": "Which NumPy function is used to create an array?",
        "options": {"a": "np.list()", "b": "np.create()", "c": "np.array()", "d": "np.make()"},
        "answer": "c"
    },
    {
        "id": 10,
        "question": "Which statement immediately stops a Python loop?",
        "options": {"a": "stop", "b": "exit", "c": "continue", "d": "break"},
        "answer": "d"
    }
]

class Submission(BaseModel):
    answers: Dict[str, str]

@app.get("/questions")
def get_questions():
    return [
        {
            "id": q["id"],
            "question": q["question"],
            "options": q["options"]
        }
        for q in QUESTIONS
    ]

@app.post("/submit")
def submit_quiz(data: Submission):
    score = 0
    for q in QUESTIONS:
        if data.answers.get(str(q["id"])) == q["answer"]:
            score += 1
    return {
        "total": len(QUESTIONS),
        "score": score,
        "percentage": round((score / len(QUESTIONS)) * 100, 1)
    }


if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=False)
