import tkinter as tk
from tkinter import messagebox
from datetime import datetime
import json
import os

import requests
from openpyxl import Workbook, load_workbook


API_URL = "http://127.0.0.1:8000"
TIME_PER_QUESTION = 20
MAX_WARNINGS = 2


class QuizApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Quiz 2026")
        self.root.geometry("880x620")
        self.root.minsize(780, 560)
        self.root.configure(bg="#eef2ff")

        self.questions = []
        self.current_index = 0
        self.answers = {}
        self.time_left = TIME_PER_QUESTION
        self.timer_id = None
        self.warnings = 0
        self.quiz_finished = False
        self.ignore_focus = False

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self.root.bind("<FocusOut>", self.on_tab_shift)
        self.load_questions()

    def load_questions(self):
        try:
            response = requests.get(f"{API_URL}/questions", timeout=5)
            response.raise_for_status()
            questions = response.json()
            if not isinstance(questions, list) or not questions:
                raise ValueError("API ne koi valid quiz questions nahi diye.")
            self.questions = questions
        except Exception as exc:
            messagebox.showerror(
                "Server not reachable",
                "Quiz API se connect nahi ho saka.\n\n"
                "Terminal mein server start karein:\n"
                "py -3 main.py\n\n"
                f"Error: {exc}",
            )
            self.root.destroy()
            return

        self.build_ui()
        self.show_question()

    def build_ui(self):
        header = tk.Frame(self.root, bg="#312e81", height=92)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="QUIZ 2026",
            font=("Segoe UI", 22, "bold"),
            fg="white",
            bg="#312e81",
        ).pack(side="left", padx=34, pady=22)

        tk.Label(
            header,
            text="KNOWLEDGE DASHBOARD",
            font=("Segoe UI", 9, "bold"),
            fg="#c7d2fe",
            bg="#312e81",
        ).place(relx=1.0, x=-34, y=34, anchor="ne")

        body = tk.Frame(self.root, bg="#eef2ff")
        body.pack(fill="both", expand=True, padx=34, pady=28)

        stats = tk.Frame(body, bg="#eef2ff")
        stats.pack(fill="x")

        self.progress_label = tk.Label(
            stats,
            text="",
            font=("Segoe UI", 11, "bold"),
            fg="#3730a3",
            bg="#eef2ff",
        )
        self.progress_label.pack(side="left")

        self.warning_label = tk.Label(
            stats,
            text=f"Warnings 0/{MAX_WARNINGS}",
            font=("Segoe UI", 10, "bold"),
            fg="#b45309",
            bg="#eef2ff",
        )
        self.warning_label.pack(side="left", padx=25)

        self.timer_label = tk.Label(
            stats,
            text="",
            font=("Segoe UI", 12, "bold"),
            fg="#dc2626",
            bg="#eef2ff",
        )
        self.timer_label.pack(side="right")

        self.progress = tk.Canvas(body, height=8, bg="#dbeafe", highlightthickness=0)
        self.progress.pack(fill="x", pady=(10, 18))

        card = tk.Frame(body, bg="white", highlightthickness=1, highlightbackground="#dbe3f0")
        card.pack(fill="both", expand=True)

        self.question_label = tk.Label(
            card,
            text="",
            font=("Segoe UI", 16, "bold"),
            fg="#172554",
            bg="white",
            wraplength=760,
            justify="left",
            anchor="w",
        )
        self.question_label.pack(fill="x", padx=28, pady=(26, 18))

        self.selected_option = tk.StringVar(value="")
        self.selected_option.trace_add("write", lambda *_: self.update_next_state())
        self.option_buttons = {}
        option_frame = tk.Frame(card, bg="white")
        option_frame.pack(fill="both", expand=True, padx=28)

        for key in ("a", "b", "c", "d"):
            button = tk.Radiobutton(
                option_frame,
                text="",
                variable=self.selected_option,
                value=key,
                font=("Segoe UI", 12),
                fg="#1e293b",
                bg="white",
                activebackground="white",
                selectcolor="white",
                anchor="w",
                padx=12,
                pady=7,
                relief="flat",
                bd=0,
                highlightthickness=1,
                highlightbackground="#cbd5e1",
                indicatoron=True,
            )
            button.pack(fill="x", pady=5)
            self.option_buttons[key] = button

        actions = tk.Frame(body, bg="#eef2ff")
        actions.pack(fill="x", pady=(18, 0))

        self.next_btn = tk.Button(
            actions,
            text="Next Question",
            command=self.next_question,
            font=("Segoe UI", 11, "bold"),
            fg="white",
            bg="#4f46e5",
            activebackground="#3730a3",
            activeforeground="white",
            relief="flat",
            padx=24,
            pady=10,
            cursor="hand2",
        )
        self.next_btn.pack(side="right")
        self.update_next_state()

    def update_next_state(self):
        if not hasattr(self, "next_btn"):
            return
        if self.selected_option.get():
            self.next_btn.config(state="normal", cursor="hand2")
        else:
            self.next_btn.config(state="disabled", cursor="arrow")

    def draw_progress(self):
        self.progress.update_idletasks()
        width = self.progress.winfo_width()
        self.progress.delete("all")
        fraction = (self.current_index + 1) / len(self.questions)
        self.progress.create_rectangle(0, 0, max(1, int(width * fraction)), 8, fill="#4f46e5", outline="")

    def show_question(self):
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None

        question = self.questions[self.current_index]
        total = len(self.questions)
        self.progress_label.config(text=f"Question {self.current_index + 1} of {total}")
        self.question_label.config(text=f"Q{question['id']}. {question['question']}")
        self.selected_option.set("")

        for key, button in self.option_buttons.items():
            button.config(text=f"{key.upper()}   {question['options'][key]}")

        if self.current_index == total - 1:
            self.next_btn.config(text="Submit Quiz", bg="#059669")
        else:
            self.next_btn.config(text="Next Question", bg="#4f46e5")

        self.time_left = TIME_PER_QUESTION
        self.timer_label.config(text=f"{self.time_left}s remaining")
        self.draw_progress()
        self.update_next_state()
        self.update_timer()

    def update_timer(self):
        if self.quiz_finished:
            return
        self.timer_label.config(text=f"{self.time_left}s remaining")
        if self.time_left <= 0:
            self.next_question(auto=True)
            return
        self.time_left -= 1
        self.timer_id = self.root.after(1000, self.update_timer)

    def save_current_answer(self):
        question = self.questions[self.current_index]
        choice = self.selected_option.get()
        if choice:
            self.answers[str(question["id"])] = choice

    def next_question(self, auto=False):
        if self.quiz_finished:
            return

        choice = self.selected_option.get()
        if not choice and not auto:
            messagebox.showwarning(
                "Answer Required",
                "Aage badhne se pehle koi ek option select karein.",
            )
            return

        self.save_current_answer()
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None

        if self.current_index < len(self.questions) - 1:
            self.current_index += 1
            self.show_question()
        else:
            self.submit_quiz()

    def on_tab_shift(self, event):
        if event.widget is not self.root or self.quiz_finished or self.ignore_focus:
            return
        self.warnings += 1
        self.warning_label.config(text=f"Warnings {self.warnings}/{MAX_WARNINGS}")

        self.ignore_focus = True
        if self.warnings >= MAX_WARNINGS:
            messagebox.showwarning(
                "Quiz Terminated",
                "Multiple window changes detected. Quiz will be submitted automatically.",
            )
            self.ignore_focus = False
            self.submit_quiz()
        else:
            messagebox.showwarning(
                "Window Change Detected",
                f"Please stay in the quiz window.\nWarning {self.warnings}/{MAX_WARNINGS}",
            )
            self.ignore_focus = False

    def on_close(self):
        if self.quiz_finished:
            self.root.destroy()
            return
        self.ignore_focus = True
        confirm = messagebox.askyesno(
            "Exit Quiz?",
            "Exit aur current answers submit karein?",
        )
        self.ignore_focus = False
        if confirm:
            self.submit_quiz()

    def submit_quiz(self):
        if self.quiz_finished:
            return
        self.quiz_finished = True
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None
        self.save_current_answer()
        self.ignore_focus = True
        self.next_btn.config(text="Submitting...", state="disabled")
        self.root.update_idletasks()

        try:
            response = requests.post(
                f"{API_URL}/submit",
                json={"answers": self.answers},
                timeout=5,
            )
            response.raise_for_status()
            result = response.json()
            excel_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "quiz_results.xlsx")
            try:
                self.export_result(excel_path, result)
            except Exception as excel_exc:
                excel_path = f"Excel export failed: {excel_exc}"
            messagebox.showinfo(
                "Quiz Complete",
                "Quiz Complete!\n\n"
                f"Total Questions: {result['total']}\n"
                f"Correct Answers: {result['score']}\n"
                f"Percentage: {result['percentage']}%\n\n"
                f"{excel_path}",
            )
        except Exception as exc:
            messagebox.showerror("Submit Error", f"Score submit nahi ho saka:\n{exc}")
        finally:
            self.ignore_focus = False
            self.root.destroy()

    def export_result(self, excel_path, result):
        if os.path.exists(excel_path):
            workbook = load_workbook(excel_path)
        else:
            workbook = Workbook()
            workbook.active.title = "Results"

        if "Results" not in workbook.sheetnames:
            workbook.create_sheet("Results")
        results_sheet = workbook["Results"]
        if results_sheet.max_row == 1 and results_sheet.max_column == 1 and results_sheet["A1"].value is None:
            results_sheet.append(["Timestamp", "Total Questions", "Correct Answers", "Percentage"])

        results_sheet.append([
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            result["total"],
            result["score"],
            result["percentage"],
        ])

        if "Answers" not in workbook.sheetnames:
            workbook.create_sheet("Answers")
        answers_sheet = workbook["Answers"]
        if answers_sheet.max_row == 1 and answers_sheet.max_column == 1 and answers_sheet["A1"].value is None:
            answers_sheet.append(["Timestamp", "Selected Answers"])
        answers_sheet.append([
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            json.dumps(self.answers, ensure_ascii=False),
        ])

        workbook.save(excel_path)
        if os.name == "nt":
            try:
                os.startfile(excel_path)
            except OSError:
                pass


if __name__ == "__main__":
    root = tk.Tk()
    app = QuizApp(root)
    if root.winfo_exists():
        root.mainloop()
