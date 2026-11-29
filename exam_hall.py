
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
# --------- DATABASE ------------
con = sqlite3.connect("exam_hall.db")
cur = con.cursor()
cur.execute("""
CREATE TABLE IF NOT EXISTS students ( student_id INTEGER PRIMARY KEY,name TEXT,
    department TEXT
)
""")
cur.execute("""
CREATE TABLE IF NOT EXISTS halls (hall_id INTEGER PRIMARY KEY,hall_name TEXT,
    capacity INTEGER
)
""")
cur.execute("""
CREATE TABLE IF NOT EXISTS exams (exam_id INTEGER PRIMARY KEY,exam_name TEXT,
    exam_date TEXT
)
""")
cur.execute("""
CREATE TABLE IF NOT EXISTS allocations (allocation_id INTEGER PRIMARY KEY AUTOINCREMENT,
    exam_id INTEGER,student_id INTEGER,hall_id INTEGER
)
""")
con.commit()
# ----------- COLORS -------------
BG = "#F3F6FB"
NAVY = "#172B4D"
BLUE = "#356AE6"
WHITE = "#FFFFFF"
TEXT = "#24344D"
MUTED = "#75839A"
GREEN = "#16A085"
# ----------- MAIN WINDOW ------------
root = tk.Tk()
root.title("Exam Hall Allocation System")
root.geometry("1150x720")
root.minsize(1000, 650)
root.configure(bg=BG)
style = ttk.Style()
style.theme_use("clam")
style.configure(
    "Treeview",
    background=WHITE,foreground=TEXT,rowheight=35,fieldbackground=WHITE,
    font=("Arial", 10)
)
style.configure(
    "Treeview.Heading",background="#E7EDF7",foreground=NAVY,
    font=("Arial", 10, "bold"), padding=10
)
style.map("Treeview", background=[("selected", "#DCE8FF")])
# ------------ LAYOUT -------------
sidebar = tk.Frame(root, bg=NAVY, width=235)
sidebar.pack(side="left", fill="y")
sidebar.pack_propagate(False)
main = tk.Frame(root, bg=BG)
main.pack(side="left", fill="both", expand=True)
# ---------- SIDEBAR ----------
tk.Label(
    sidebar,
    text="  EXAM\n  MANAGER", font=("Arial", 21, "bold"),bg=NAVY,fg=WHITE,
    justify="left"
).pack(anchor="w", pady=(35, 10))
tk.Label(
    sidebar,
    text="  HALL ALLOCATION SYSTEM",font=("Arial", 9),bg=NAVY,
    fg="#AFC5E8"
).pack(anchor="w", pady=(0, 30))
# --------CONTENT AREA --------
content = tk.Frame(main, bg=BG)
content.pack(fill="both", expand=True, padx=30, pady=25)
def clear_content():
    for widget in content.winfo_children():
        widget.destroy()
def heading(title, subtitle=""):
    tk.Label(
        content,text=title,font=("Arial", 23, "bold"),bg=BG,fg=NAVY
    ).pack(anchor="w", pady=(5, 5))
    if subtitle:
        tk.Label(
            content,text=subtitle,font=("Arial", 10),bg=BG,
            fg=MUTED
        ).pack(anchor="w", pady=(0, 20))
def get_count(table):
    cur.execute(f"SELECT COUNT(*) FROM {table}")
    return cur.fetchone()[0]
def show_table(title, subtitle, columns, records):
    clear_content()
    heading(title, subtitle)
    table_frame = tk.Frame(content, bg=WHITE)
    table_frame.pack(fill="both", expand=True)
    tree = ttk.Treeview(
        table_frame,
        columns=columns,
        show="headings"
    )
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, anchor="center", width=140)
    for row in records:
        tree.insert("", "end", values=row)
    scrollbar = ttk.Scrollbar(
        table_frame,
        orient="vertical",
        command=tree.yview
    )
    tree.configure(yscrollcommand=scrollbar.set)
    tree.pack(side="left", fill="both", expand=True, padx=10, pady=10)
    scrollbar.pack(side="right", fill="y")
    if not records:
        tk.Label(
            content,
            text="No records found.",bg=BG,fg=MUTED,font=("Arial", 11)
        ).pack(pady=10)
# ----- DASHBOARD -------
def dashboard():
    clear_content()
    heading(
        "Dashboard",
        "Welcome to the Exam Hall Allocation System"
    )
    # Statistics
    stats = tk.Frame(content, bg=BG)
    stats.pack(fill="x", pady=15)
    data = [
        ("STUDENTS", get_count("students"), BLUE),
        ("EXAM HALLS", get_count("halls"), GREEN),
        ("EXAMINATIONS", get_count("exams"), "#E69B28"),
        ("ALLOCATIONS", get_count("allocations"), "#8B5CF6")
    ]
    for title, number, color in data:
        card = tk.Frame(stats, bg=WHITE, padx=15, pady=20)
        card.pack(side="left", fill="both", expand=True, padx=5)
        tk.Label(
            card,text=title,bg=WHITE,fg=MUTED,
            font=("Arial", 9, "bold")
        ).pack(anchor="w")
        tk.Label(
            card,
            text=str(number),bg=WHITE,fg=color,
            font=("Arial", 26, "bold")
        ).pack(anchor="w", pady=8)
    # Quick access
    tk.Label(
        content,
        text="Quick Actions",font=("Arial", 16, "bold"),
        bg=BG, fg=NAVY
    ).pack(anchor="w", pady=(25, 12))
    quick = tk.Frame(content, bg=BG)
    quick.pack(fill="x")
    quick_buttons = [
        ("+  Add Student", add_student_page),
        ("+  Add Hall", add_hall_page),
        ("+  Add Exam", add_exam_page),
        ("  Allocate Student", allocate_page)
    ]
    for text, command in quick_buttons:
        tk.Button(
            quick,
            text=text,command=command,bg=WHITE,fg=BLUE,
            font=("Arial", 11, "bold"),relief="flat",padx=15,
            pady=18,cursor="hand2"
        ).pack(fill="x", pady=5)
    tk.Label(
        content,
        text="Manage students, examinations, halls and seating allocations.",
        bg=BG,
        fg=MUTED,
        font=("Arial", 10)
    ).pack(anchor="w", pady=20)
# ------- BUTTON STYLE ---------
def menu_button(text, command):
    btn = tk.Button(
        sidebar,
        text=text,command=command,bg=NAVY,fg=WHITE,
        activebackground="#29466E",activeforeground=WHITE,
        font=("Arial", 11),relief="flat",anchor="w",padx=25, pady=12,
        cursor="hand2"
    )
    btn.pack(fill="x", padx=10, pady=3)
# -------- STUDENT ---------
def add_student_page():
    form_page(
        "Add Student",
        "Enter student information",
        [("Student ID", "id"), ("Name", "name"), ("Department", "dept")],
        save_student
    )
def save_student(values):
    try:
        cur.execute(
            "INSERT INTO students VALUES (?, ?, ?)",
            (int(values["id"]), values["name"], values["dept"])
        )
        con.commit()
        messagebox.showinfo("Success", "Student added successfully!")
        dashboard()
    except sqlite3.IntegrityError:
        messagebox.showerror("Error", "Student ID already exists!")
    except ValueError:
        messagebox.showerror("Error", "Student ID must be a number!")
def view_students():
    cur.execute("SELECT * FROM students")
    show_table(
        "Students",
        "Registered student records",
        ("Student ID", "Name", "Department"),
        cur.fetchall()
    )
# ------- HALL --------
def add_hall_page():
    form_page(
        "Add Examination Hall",
        "Enter hall information",
        [("Hall ID", "id"), ("Hall Name", "name"), ("Capacity", "capacity")],
        save_hall
    )
def save_hall(values):
    try:
        capacity = int(values["capacity"])
        hall_id = int(values["id"])
        if capacity <= 0:
            messagebox.showerror("Error", "Capacity must be greater than zero!")
            return
        cur.execute(
            "INSERT INTO halls VALUES (?, ?, ?)",
            (hall_id, values["name"], capacity)
            )
        con.commit()
        messagebox.showinfo("Success", "Hall added successfully!")
        dashboard()
    except sqlite3.IntegrityError:
        messagebox.showerror("Error", "Hall ID already exists!")
    except ValueError:
        messagebox.showerror("Error", "ID and capacity must be numbers!")
def view_halls():
    cur.execute("SELECT * FROM halls")
    show_table(
        "Examination Halls",
        "Hall details and seating capacity",
        ("Hall ID", "Hall Name", "Capacity"),
        cur.fetchall()
    )
# ------- EXAM ----------
def add_exam_page():
    form_page(
        "Add Examination",
        "Enter examination information",
        [("Exam ID", "id"), ("Exam Name", "name"), ("Exam Date", "date")],
        save_exam
    )
def save_exam(values):
    try:
        cur.execute(
            "INSERT INTO exams VALUES (?, ?, ?)",
            (int(values["id"]), values["name"], values["date"])
        )
        con.commit()
        messagebox.showinfo("Success", "Exam added successfully!")
        dashboard()
    except sqlite3.IntegrityError:
        messagebox.showerror("Error", "Exam ID already exists!")
    except ValueError:
        messagebox.showerror("Error", "Exam ID must be a number!")
def view_exams():
    cur.execute("SELECT * FROM exams")
    show_table(
        "Examinations",
        "Scheduled examination records",
        ("Exam ID", "Exam Name", "Exam Date"),
        cur.fetchall()
    )
# ------- FORM PAGE ---------
def form_page(title, subtitle, fields, save_function):
    clear_content()
    heading(title, subtitle)
    form = tk.Frame(content, bg=WHITE, padx=25, pady=25)
    form.pack(fill="x", pady=10)
    entries = {}
    for label, key in fields:
        tk.Label(
            form,
            text=label,bg=WHITE,fg=TEXT,
            font=("Arial", 10, "bold")
        ).pack(anchor="w", pady=(8, 4))
        entry = tk.Entry(
            form,
            font=("Arial", 11),
            relief="solid",
            bd=1
        )
        entry.pack(fill="x", ipady=8)
        entries[key] = entry
    def submit():
        values = {
            key: entry.get().strip()
            for key, entry in entries.items()
        }
        if any(value == "" for value in values.values()):
            messagebox.showwarning("Warning", "Please fill all fields!")
            return
        save_function(values)
    tk.Button(
        form,
        text="Save Record",command=submit,bg=BLUE,fg=WHITE,
        font=("Arial", 11, "bold"),relief="flat",padx=15,pady=10,
        cursor="hand2"
    ).pack(fill="x", pady=(20, 5))
# ---------- ALLOCATION --------
def allocate_page():
    form_page(
        "Allocate Student",
        "Assign a student to an examination hall",
        [
            ("Exam ID", "exam"),
            ("Student ID", "student"),
            ("Hall ID", "hall")
        ],
        save_allocation
    )
def save_allocation(values):
    try:
        exam_id = int(values["exam"])
        student_id = int(values["student"])
        hall_id = int(values["hall"])
        # Exam check
        cur.execute("SELECT * FROM exams WHERE exam_id=?", (exam_id,))
        exam = cur.fetchone()
        if not exam:
            messagebox.showerror("Error", "Exam ID does not exist!")
            return
        # Student check
        cur.execute(
            "SELECT * FROM students WHERE student_id=?",
            (student_id,)
        )
        student = cur.fetchone()
        if not student:
            messagebox.showerror("Error", "Student ID does not exist!")
            return
        # Duplicate check
        cur.execute("""
            SELECT * FROM allocations
            WHERE exam_id=? AND student_id=?
        """, (exam_id, student_id))
        if cur.fetchone():
            messagebox.showerror(
                "Error", "Student is already allocated for this exam!"
            )
            return
        # Date conflict check
        cur.execute("""
            SELECT exams.exam_date
            FROM allocations
            JOIN exams ON allocations.exam_id = exams.exam_id
            WHERE allocations.student_id = ?
            AND allocations.exam_id != ?
            AND exams.exam_date = (
                SELECT exam_date FROM exams WHERE exam_id = ?
            )
        """, (student_id, exam_id, exam_id))
        if cur.fetchone():
            messagebox.showerror(
                "Error", "Student already has an exam on this date!"
            )
            return
        # Hall check
        cur.execute("SELECT * FROM halls WHERE hall_id=?", (hall_id,))
        hall = cur.fetchone()
        if not hall:
            messagebox.showerror("Error", "Hall ID does not exist!")
            return
        # Capacity check
        cur.execute("""
            SELECT COUNT(*) FROM allocations
            WHERE exam_id=? AND hall_id=?
        """, (exam_id, hall_id))
        count = cur.fetchone()[0]
        if count >= hall[2]:
            messagebox.showerror("Error", "Hall is full!")
            return
        # Save allocation
        cur.execute("""
            INSERT INTO allocations (exam_id, student_id, hall_id)
            VALUES (?, ?, ?)
        """, (exam_id, student_id, hall_id))
        con.commit()
        messagebox.showinfo(
            "Success",
            "Student allocated successfully!"
        )
        dashboard()
    except ValueError:
        messagebox.showerror("Error", "IDs must be numeric!")
# ---------- VIEW ALLOCATIONS ----------
def view_allocations():
    clear_content()
    heading("Allocation by Hall", "View students assigned to examination halls")
    exam_box = tk.Frame(content, bg=WHITE, padx=15, pady=15)
    exam_box.pack(fill="x")
    tk.Label(
        exam_box,
        text="Enter Exam ID",bg=WHITE,fg=TEXT,font=("Arial", 10, "bold")
    ).pack(side="left", padx=5)
    exam_entry = tk.Entry(exam_box, font=("Arial", 11), width=15)
    exam_entry.pack(side="left", padx=10, ipady=5)
    result_frame = tk.Frame(content, bg=WHITE)
    result_frame.pack(fill="both", expand=True, pady=15)
    def search():
        for widget in result_frame.winfo_children():
            widget.destroy()
        try:
            exam_id = int(exam_entry.get())
            cur.execute("""
                SELECT students.student_id, students.name, halls.hall_name
                FROM allocations
                JOIN students ON allocations.student_id = students.student_id
                JOIN halls ON allocations.hall_id = halls.hall_id
                WHERE allocations.exam_id = ?
            """, (exam_id,))
            records = cur.fetchall()
            table = ttk.Treeview(
                result_frame,
                columns=("Student ID", "Name", "Hall"),
                show="headings"
            )
            for col in ("Student ID", "Name", "Hall"):
                table.heading(col, text=col)
                table.column(col, anchor="center", width=160)
            for record in records:
                table.insert("", "end", values=record)
            table.pack(fill="both", expand=True, padx=10, pady=10)
            if not records:
                messagebox.showinfo(
                    "Information", "No allocations found for this exam."
                )
        except ValueError:
            messagebox.showerror("Error", "Enter a valid Exam ID!")
    tk.Button(
        exam_box,
        text="Search",command=search,bg=BLUE,fg=WHITE,
        font=("Arial", 10, "bold"),relief="flat",padx=15,pady=5
    ).pack(side="left", padx=5)
# ------VIEW BY STUDENT ------
def view_student_allocation():
    clear_content()
    heading("Allocation by Student", "View examination details for a student")
    search_frame = tk.Frame(content, bg=WHITE, padx=15, pady=15)
    search_frame.pack(fill="x")
    tk.Label(
        search_frame,
        text="Student ID",bg=WHITE,fg=TEXT,
        font=("Arial", 10, "bold")
    ).pack(side="left", padx=5)
    entry = tk.Entry(search_frame, font=("Arial", 11), width=15)
    entry.pack(side="left", padx=10, ipady=5)
    result_frame = tk.Frame(content, bg=WHITE)
    result_frame.pack(fill="both", expand=True, pady=15)
    def search():
        for widget in result_frame.winfo_children():
            widget.destroy()
        try:
            student_id = int(entry.get())
            cur.execute("""
                SELECT exams.exam_name, exams.exam_date, halls.hall_name
                FROM allocations
                JOIN exams ON allocations.exam_id = exams.exam_id
                JOIN halls ON allocations.hall_id = halls.hall_id
                WHERE allocations.student_id = ?
            """, (student_id,))
            records = cur.fetchall()
            table = ttk.Treeview(
                result_frame,
                columns=("Exam", "Date", "Hall"),
                show="headings"
            )
            for col in ("Exam", "Date", "Hall"):
                table.heading(col, text=col)
                table.column(col, anchor="center", width=160)
            for record in records:
                table.insert("", "end", values=record)
            table.pack(fill="both", expand=True, padx=10, pady=10)
            if not records:
                messagebox.showinfo(
                    "Information", "No allocation found for this student."
                )
        except ValueError:
            messagebox.showerror("Error", "Enter a valid Student ID!")
    tk.Button(
        search_frame,
        text="Search",command=search,bg=BLUE,fg=WHITE,font=("Arial", 10, "bold"),
        relief="flat",
        padx=15,
        pady=5
    ).pack(side="left", padx=5)
# ----------- NAVIGATION -----------
menu_button("Dashboard", dashboard)
menu_button("Add Student", add_student_page)
menu_button("View Students", view_students)
menu_button("Add Hall", add_hall_page)
menu_button("View Halls", view_halls)
menu_button("Add Exam", add_exam_page)
menu_button("View Exams", view_exams)
menu_button("Allocate Student", allocate_page)
menu_button("Allocation by Hall", view_allocations)
menu_button("Allocation by Student", view_student_allocation)
tk.Button(
    sidebar,
    text="Exit",command=lambda: (
        con.close(),
        root.destroy()
    ),
    bg="#C0392B",fg=WHITE,
    font=("Arial", 11, "bold"),relief="flat",padx=25,pady=12,cursor="hand2"
).pack(fill="x", padx=10, pady=(20, 5))
# Start dashboard
dashboard()
root.mainloop()
