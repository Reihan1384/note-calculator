import os
import re
import time
import tkinter as tk
from tkinter import messagebox
import subprocess
import platform
import sympy as sp
from sympy.parsing.sympy_parser import parse_expr

# ======================= root window =======================
root = tk.Tk()
root.title("Notebook + Calculator")
root.geometry("800x800")
root.configure(bg="#2A2E4E")

def show_frame(frame):
    frame.tkraise()

# ======================= frames ==========================
main_frame = tk.Frame(root, bg="#2A2E4E")
note_frame = tk.Frame(root, bg="#2A2E4E")
calc_frame = tk.Frame(root, bg="#2A2E4E")
for frame in (main_frame, note_frame, calc_frame):
    frame.place(x=0, y=0, relwidth=1, relheight=1)

show_frame(main_frame)

# ======================= main page =======================
note_btn = tk.Button(main_frame, text="یادداشت", width=15, height=6, bg="#ECBA82", fg="#000",
                     font=("Arial", 16, "bold"), command=lambda: show_frame(note_frame))
note_btn.pack(pady=50)

calc_btn = tk.Button(main_frame, text="ماشین حساب", width=15, height=6, bg="#ECBA82", fg="#000",
                     font=("Arial", 16, "bold"), command=lambda: show_frame(calc_frame))
calc_btn.pack(pady=50)

def back_to_homepage():
    main_frame.tkraise()

# ======================= notebook ===========================
file_name = time.strftime("%Y%m%d%H%M%S") + '.txt'

def save_note(text):
    with open(file_name, 'w', encoding='utf-8') as f:
        f.write(text)
        messagebox.showinfo("موفقیت","فایل با موفقیت ذخیره شد!")

def show_note():
    try:
        note_text.delete("1.0", tk.END)
        if platform.system() == "Windows":
            os.startfile(file_name)
        elif platform.system() == "Darwin":
            subprocess.call(["open", file_name])
        else:
            subprocess.call(["xdg-open", file_name])
    except FileNotFoundError:
        print("فایل وجود ندارد")

def apply_direction():
    text = note_text.get("1.0", "end-1c")
    note_text.tag_delete("rtl")
    note_text.tag_delete("ltr")

    idx = "1.0"
    while True:
        line_end = note_text.index(f"{idx} lineend")
        line_text = note_text.get(idx, line_end)

        persian_count = sum(1 for ch in line_text if '\u0600' <= ch <= '\u06FF')
        english_count = sum(1 for ch in line_text if ('a' <= ch <= 'z') or ('A' <= ch <= 'Z'))

        if persian_count > english_count:
            note_text.tag_add("rtl", idx, line_end)
        else:
            note_text.tag_add("ltr", idx, line_end)

        if note_text.compare(line_end, "==", "end-1c"):
            break
        idx = note_text.index(f"{line_end}+1c")

    note_text.tag_configure("rtl", justify="right", lmargin1=5, lmargin2=5, rmargin=5)
    note_text.tag_configure("ltr", justify="left", lmargin1=5, lmargin2=5, rmargin=5)

def auto_rtl(event=None):
    root.after(1, apply_direction)

# ======================= Note Frame widgets ==========================
homepage_note = tk.Button(note_frame, text="صفحه اصلی", bg="#ECBA82", fg="#000",
                          command=back_to_homepage, font=("Arial", 14, "bold"))
homepage_note.pack(side=tk.TOP, pady=15)

text_frame = tk.Frame(note_frame, bg="#2A2E4E")
text_frame.pack(padx=30, pady=20, fill=tk.BOTH, expand=True)

scrollbar = tk.Scrollbar(text_frame)
scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

note_text = tk.Text(
    text_frame, yscrollcommand=scrollbar.set, width=60, height=20,
    bg="#FFFFFF", fg="#000", font=("Tahoma", 14), wrap=tk.WORD
)
note_text.pack(fill=tk.BOTH, expand=True)
scrollbar.configure(command=note_text.yview)

# Bind for type and paste
note_text.bind("<KeyRelease>", auto_rtl)
note_text.bind("<<Paste>>", auto_rtl)

button_note_frame = tk.Frame(note_frame, bg="#2A2E4E")
button_note_frame.pack(pady=20)

save_note_btn = tk.Button(button_note_frame, text="ذخیره", width=12, height=2,
                          bg="#ECBA82", fg="#000",
                          command=lambda: save_note(note_text.get("1.0", "end-1c")),
                          font=("Arial", 16, "bold"))
save_note_btn.pack(side=tk.LEFT, padx=20)

show_note_btn = tk.Button(button_note_frame, text="نمایش", width=12, height=2,
                          bg="#ECBA82", fg="#000",
                          command=show_note, font=("Arial", 16, "bold"))
show_note_btn.pack(side=tk.LEFT, padx=20)

# ======================= calculator ===========================
def calc():
    try:
        expression = calc_input.get().strip()
        if not expression:
            raise ValueError("empty")

        is_integral = expression.startswith("∫")
        expression_clean = expression.replace("∫", "integral")
        expression_clean = expression_clean.replace("π", "pi").replace("Π", "pi").replace("∞", "oo")
        expression_clean = expression_clean.replace("^", "**").replace("√", "sqrt")

        expression_clean = re.sub(r'd\s+([a-zA-Z]+)', r'd\1', expression_clean)
        expression_clean = re.sub(r"sqrt([0-9]+)", lambda m: f"sqrt({m.group(1)})", expression_clean)
        expression_clean = re.sub(r"(\d)(sqrt\()", r"\1*\2", expression_clean)

        safe_funcs = {
            'sin': sp.sin, 'cos': sp.cos, 'tan': sp.tan,
            'exp': sp.exp, 'log': sp.log, 'sqrt': sp.sqrt,
            'diff': sp.diff, 'integrate': sp.integrate,
            'pi': sp.pi, 'oo': sp.oo, 'E': sp.E
        }

        words = re.findall(r'\b[a-zA-Z]+\b', expression_clean)
        reserved = set(safe_funcs.keys())
        vars_found = sorted({w for w in words if w not in reserved})
        symbols_dict = {v: sp.Symbol(v) for v in vars_found}
        safe_locals = {**symbols_dict, **safe_funcs}

        if is_integral:
            if "_" in expression_clean and "d" in expression_clean:
                pattern = r'integral_([^_]+)_([^\s]+)\s+(.+)\s*d([a-zA-Z])'
                match = re.match(pattern, expression_clean)
                if match:
                    a_str, b_str, func_str, var_str = match.groups()
                    var = symbols_dict.get(var_str, sp.Symbol(var_str))
                    func = parse_expr(func_str, local_dict=safe_locals, evaluate=False)
                    a = parse_expr(a_str, local_dict=safe_locals)
                    b = parse_expr(b_str, local_dict=safe_locals)
                    symbolic_result = sp.integrate(func, (var, a, b))
                    result = symbolic_result.evalf()
                else:
                    raise ValueError("فرمت انتگرال معین نادرست است")
            elif "d" in expression_clean:
                pattern = r'integral\s+(.+)\s*d([a-zA-Z])'
                match = re.match(pattern, expression_clean)
                if match:
                    func_str, var_str = match.groups()
                    var = symbols_dict.get(var_str, sp.Symbol(var_str))
                    func = parse_expr(func_str, local_dict=safe_locals, evaluate=False)
                    result = sp.integrate(func, var)
                else:
                    raise ValueError("فرمت انتگرال نامعین نادرست است")
            else:
                raise ValueError("فرمت انتگرال نادرست است")
        else:
            result = parse_expr(expression_clean, local_dict=safe_locals, evaluate=True)
            result = sp.simplify(result)
            if result.is_number:
                result = result.evalf()

        calc_result.delete(0, tk.END)
        calc_result.insert(0, str(result))

    except Exception as e:
        messagebox.showerror("خطا", f"عبارت نامعتبر است:\n{type(e).__name__}: {e}")

history = "history.txt"

def save_calc(result):
    try:
        inputs = calc_input.get()
        result = calc_result.get()

        if not inputs or not result:
            messagebox.showwarning("هشدار","ابتدا مقداری برای محاسبه وارد کنید")
            return

        timestamp = time.strftime("%Y%m%d-%H:%M:%S")
        entries = f"{inputs} : {result} , {timestamp}\n"

        with open(history, 'a', encoding='utf-8') as file:
            file.write(entries)
            messagebox.showinfo("موفقیت","محاسبات با موفقیت ذخیره شد")
    except Exception as e:
        messagebox.showerror("خطا", f"خطا در ذخیره سازی:\n{e}")

def show_save_calc():
    try:
        if not os.path.exists(history):
            messagebox.showinfo("اطلاع", "هنوز تاریخچه‌ای وجود ندارد")
            return

        if platform.system() == "Windows":
            os.startfile(history)
        elif platform.system() == "Darwin":
            subprocess.call(["open", history])
        else:
            subprocess.call(["xdg-open", history])

    except Exception as e:
        messagebox.showerror("خطا", f"خطا در نمایش تاریخچه:\n{e}")

# --------- Calculator Frame widgets ---------
homepage_calc = tk.Button(calc_frame, text="صفحه اصلی", bg="#ECBA82", fg="#000",
                          command=back_to_homepage, font=("Arial", 14, "bold"))
homepage_calc.pack(side=tk.TOP, pady=15)

form_frame = tk.Frame(calc_frame, bg="#2A2E4E")
form_frame.pack(pady=20)

input_label = tk.Label(form_frame, text="ورودی", bg="#2A2E4E", fg="#FFFFFF", font=("Arial", 18, "bold"))
input_label.grid(row=0, column=0, padx=20, pady=15, sticky="e")

calc_input = tk.Entry(form_frame, width=30, bg="#FFFFFF", fg="#000", font=("Arial", 16))
calc_input.grid(row=0, column=1, padx=20, pady=15)

result_label = tk.Label(form_frame, text="نتیجه", bg="#2A2E4E", fg="#FFFFFF", font=("Arial", 18, "bold"))
result_label.grid(row=1, column=0, padx=20, pady=15, sticky="e")

calc_result = tk.Entry(form_frame, width=30, bg="#FFFFFF", fg="#000", font=("Arial", 16))
calc_result.grid(row=1, column=1, padx=20, pady=15)

# --------- Calculator Buttons ---------
keys_frame = tk.Frame(calc_frame, bg="#2A2E4E")
keys_frame.pack(pady=10)

def backspace():
    current = calc_input.get()
    if current:
        calc_input.delete(len(current)-1, tk.END)

def clear():
    calc_input.delete(0, tk.END)
    calc_result.delete(0, tk.END)

def clear_result():
    calc_result.delete(0, tk.END)

def insert_to_input(value):
    calc_input.insert(tk.END, value)

buttons = [
    ("C", "C", 0, 0), ("CE", "CE", 0, 1), ("←", "BACK", 0, 2), ("÷", "/", 0, 3),
    ("sin", "sin(", 0, 4), ("x", "x", 0, 5), ("∫", "∫", 0, 6),
    ("7", "7", 1, 0), ("8", "8", 1, 1), ("9", "9", 1, 2), ("×", "*", 1, 3),
    ("cos", "cos(", 1, 4), ("y", "y", 1, 5), ("_", "_", 1, 6),
    ("4", "4", 2, 0), ("5", "5", 2, 1), ("6", "6", 2, 2), ("-", "-", 2, 3),
    ("tan", "tan(", 2, 4), ("z", "z", 2, 5), ("^", "^", 2, 6),
    ("1", "1", 3, 0), ("2", "2", 3, 1), ("3", "3", 3, 2), ("+", "+", 3, 3),
    ("log", "log(", 3, 4), ("√", "√", 3, 5), ("d_", "d", 3, 6),
    ("0", "0", 4, 0), (".", ".", 4, 1), ("(", "(", 4, 2), (")", ")", 4, 3),
    ("exp", "exp(", 4, 4), ("space", " ", 4, 5), ("π", "π", 4, 6)
]

for text, value, r, c in buttons:
    def cmd(v=value):
        if v == "C":
            clear()
        elif v == "CE":
            clear_result()
        elif v == "BACK":
            backspace()
        else:
            insert_to_input(v)
    btn = tk.Button(keys_frame, text=text, width=6, height=2,
                    bg="#ECBA82", fg="#000", font=("Arial", 16, "bold"),
                    command=cmd)
    btn.grid(row=r, column=c, sticky="nsew", padx=5, pady=5)

# --------- Bottom buttons: =, save, history ---------
bottom_frame = tk.Frame(calc_frame, bg="#2A2E4E")
bottom_frame.pack(pady=10)

equal_btn = tk.Button(bottom_frame, text="=", width=10, height=2, bg="#ECBA82", fg="#000",
                      font=("Arial", 16, "bold"), command=calc)
equal_btn.pack(side=tk.LEFT, padx=5)

save_calc_btn = tk.Button(bottom_frame, text="ذخیره محاسبات", width=14, height=2,
                          bg="#ECBA82", fg="#000", font=("Arial", 16, "bold"),
                          command=lambda: save_calc(calc_result.get()))
save_calc_btn.pack(side=tk.LEFT, padx=5)

show_calc_btn = tk.Button(bottom_frame, text="نمایش تاریخچه", width=14, height=2,
                          bg="#ECBA82", fg="#000", font=("Arial", 16, "bold"),
                          command=show_save_calc)
show_calc_btn.pack(side=tk.LEFT, padx=5)

# ======================= run =======================
root.mainloop()
