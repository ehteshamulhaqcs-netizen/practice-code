"""Professional Calculator (Tkinter). Run: python calculator.py"""

import ast
import math
import operator
import tkinter as tk

OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


def _evaluate(node):
    """Sirf numbers aur math operators ko hal karta hai (eval se mehfooz)."""
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return float(node.value)
    if isinstance(node, ast.UnaryOp) and type(node.op) in OPERATORS:
        return OPERATORS[type(node.op)](_evaluate(node.operand))
    if isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
        return OPERATORS[type(node.op)](_evaluate(node.left), _evaluate(node.right))
    raise ValueError("Invalid expression")


def calculate(expression):
    """Expression ka jawab string mein deta hai."""
    result = _evaluate(ast.parse(expression, mode="eval").body)
    if isinstance(result, complex) or not math.isfinite(result):
        raise ValueError("Invalid result")
    return f"{result:.12g}"


class Calculator(tk.Tk):
    BUTTONS = [
        ["C", "⌫", "%", "/"],
        ["7", "8", "9", "*"],
        ["4", "5", "6", "-"],
        ["1", "2", "3", "+"],
        ["(", "0", ")", "^"],
        [".", "√", "±", "="],
    ]

    def __init__(self):
        super().__init__()
        self.title("Calculator")
        self.geometry("360x580")
        self.minsize(320, 500)
        self.configure(bg="#1e1e1e")

        self.expression = tk.StringVar()
        self.history = tk.StringVar()

        self._build_display()
        self._build_buttons()
        self.bind("<Key>", self._on_key)

    def _build_display(self):
        for variable, size, color in (
            (self.history, 12, "#888888"),
            (self.expression, 28, "#ffffff"),
        ):
            tk.Label(
                self, textvariable=variable, anchor="e", bg="#1e1e1e",
                fg=color, font=("Segoe UI", size), padx=16, pady=8,
            ).pack(fill="x")

    def _build_buttons(self):
        frame = tk.Frame(self, bg="#1e1e1e")
        frame.pack(expand=True, fill="both", padx=8, pady=8)

        for row, labels in enumerate(self.BUTTONS):
            frame.rowconfigure(row, weight=1)
            for column, label in enumerate(labels):
                frame.columnconfigure(column, weight=1)
                if label == "=":
                    color = "#0e639c"
                elif label.isdigit() or label == ".":
                    color = "#3a3a3a"
                else:
                    color = "#2b2b2b"
                tk.Button(
                    frame, text=label, font=("Segoe UI", 16), bg=color,
                    fg="#ffffff", activebackground="#555555",
                    activeforeground="#ffffff", bd=0,
                    command=lambda value=label: self.press(value),
                ).grid(row=row, column=column, sticky="nsew", padx=3, pady=3)

    def press(self, value):
        current = self.expression.get()
        if current == "Error":
            current = ""

        if value == "C":
            self.expression.set("")
            self.history.set("")
        elif value == "⌫":
            self.expression.set(current[:-1])
        elif value == "=":
            self._solve(current, current)
        elif value == "√":
            self._solve(f"({current})**0.5" if current else "", f"√({current})")
        elif value == "±":
            if current:
                self._solve(f"-({current})", f"±({current})")
        else:
            self.expression.set(current + value)

    def _solve(self, expression, shown):
        if not expression:
            return
        try:
            result = calculate(expression.replace("^", "**"))
        except (SyntaxError, ValueError, ZeroDivisionError, OverflowError, TypeError):
            result = "Error"
        self.history.set(f"{shown} =")
        self.expression.set(result)

    def _on_key(self, event):
        if event.keysym in ("Return", "KP_Enter"):
            self.press("=")
        elif event.keysym == "BackSpace":
            self.press("⌫")
        elif event.keysym == "Escape":
            self.press("C")
        elif event.char and event.char in "0123456789.+-*/%()^":
            self.press(event.char)


if __name__ == "__main__":
    Calculator().mainloop()