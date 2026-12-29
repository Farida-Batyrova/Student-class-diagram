"""Simple graphical interface for the Student and Course classes.

Author: Farida Batyrowa
Student number: 20253832
"""

import tkinter as tk
from tkinter import messagebox, ttk

from student import Student, Course


class StudentApp:
    """Main window: a form, a student table and a course section."""

    def __init__(self, root):
        self.root = root
        self.root.title("Student Management")
        self.root.minsize(820, 460)

        # Data is kept in memory, so it resets when the window is closed.
        self.students = {}  # student_id -> Student object
        self.courses = {
            "SE201": Course("SE201", "Object Oriented Programming", 4),
            "SE305": Course("SE305", "Database Systems", 3),
        }

        self.root.columnconfigure(1, weight=1)
        self.root.rowconfigure(0, weight=1)
        self.build_form()
        self.build_table()
        self.build_course_section()
        self.show_courses()

    # ---------- Building the window ----------

    def build_form(self):
        """Left side: one entry box for each Student attribute."""
        frame = ttk.LabelFrame(self.root, text="Student", padding=10)
        frame.grid(row=0, column=0, rowspan=2, sticky="ns", padx=10, pady=10)

        self.entries = {}
        fields = [
            ("student_id", "Student ID"),
            ("name", "Name"),
            ("email", "Email"),
            ("age", "Age"),
            ("gpa", "GPA (0-4)"),
        ]
        for field, label in fields:
            ttk.Label(frame, text=label).pack(anchor="w")
            entry = ttk.Entry(frame, width=28)
            entry.pack(fill="x", pady=(0, 8))
            self.entries[field] = entry

        buttons = [
            ("Add", self.add_student),
            ("Update", self.update_student),
            ("Delete", self.delete_student),
            ("Clear form", self.clear_form),
        ]
        for text, command in buttons:
            ttk.Button(frame, text=text, command=command).pack(fill="x", pady=2)

    def build_table(self):
        """Right side, top: the list of students."""
        frame = ttk.LabelFrame(self.root, text="Students", padding=10)
        frame.grid(row=0, column=1, sticky="nsew", padx=(0, 10), pady=(10, 5))
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)

        columns = [
            ("id", "ID", 90),
            ("name", "Name", 150),
            ("email", "Email", 170),
            ("age", "Age", 45),
            ("gpa", "GPA", 45),
            ("credits", "Credits", 60),
        ]
        self.table = ttk.Treeview(
            frame,
            columns=[column[0] for column in columns],
            show="headings",
            selectmode="browse",
            height=8,
        )
        for key, title, width in columns:
            self.table.heading(key, text=title)
            self.table.column(key, width=width)
        self.table.grid(row=0, column=0, sticky="nsew")

        scrollbar = ttk.Scrollbar(frame, command=self.table.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.table.configure(yscrollcommand=scrollbar.set)
        self.table.bind("<<TreeviewSelect>>", self.on_select)

    def build_course_section(self):
        """Right side, bottom: enroll() and drop() for the selected student."""
        frame = ttk.LabelFrame(self.root, text="Courses", padding=10)
        frame.grid(row=1, column=1, sticky="ew", padx=(0, 10), pady=(5, 10))
        frame.columnconfigure(0, weight=1)

        self.course_box = ttk.Combobox(
            frame,
            state="readonly",
            values=[f"{c.code} - {c.title}" for c in self.courses.values()],
        )
        self.course_box.current(0)
        self.course_box.grid(row=0, column=0, sticky="ew")
        ttk.Button(frame, text="Enroll", command=self.enroll).grid(
            row=0, column=1, padx=5
        )
        ttk.Button(frame, text="Drop", command=self.drop).grid(row=0, column=2)

        self.course_label = ttk.Label(frame, justify="left")
        self.course_label.grid(
            row=1, column=0, columnspan=3, sticky="w", pady=(10, 0)
        )

    # ---------- Helper methods ----------

    def selected_student(self):
        """Return the student selected in the table, or None."""
        selection = self.table.selection()
        return self.students[int(selection[0])] if selection else None

    def require_selection(self):
        student = self.selected_student()
        if student is None:
            messagebox.showwarning("No selection", "Select a student first.")
        return student

    def read_form(self):
        """Read and check the form. Raises ValueError if something is wrong."""
        text = {field: entry.get().strip() for field, entry in self.entries.items()}
        if not text["name"] or not text["email"]:
            raise ValueError("Name and email are required.")
        try:
            student_id = int(text["student_id"])
            age = int(text["age"])
        except ValueError:
            raise ValueError("Student ID and age must be whole numbers.") from None
        if student_id <= 0 or age <= 0:
            raise ValueError("Student ID and age must be positive.")
        try:
            gpa = float((text["gpa"] or "0").replace(",", "."))
        except ValueError:
            raise ValueError("GPA must be a number.") from None
        if not 0 <= gpa <= 4:
            raise ValueError("GPA must be between 0 and 4.")
        return student_id, text["name"], text["email"], age, gpa

    def refresh(self, select_id=None):
        """Redraw the table from the Student objects."""
        self.table.delete(*self.table.get_children())
        for s in self.students.values():
            self.table.insert(
                "",
                "end",
                iid=str(s.student_id),
                values=(s.student_id, s.name, s.email, s.age, s.gpa,
                        s.total_credits()),
            )
        if select_id is not None:
            self.table.selection_set(str(select_id))
        self.show_courses()

    def show_courses(self):
        """Show the courses of the selected student."""
        student = self.selected_student()
        if student is None:
            text = "Select a student to see the courses."
        elif not student.enrolled_courses:
            text = f"{student.name} is not enrolled in any course."
        else:
            lines = [
                f"- {c.code} {c.title} ({c.credits} credits)"
                for c in student.enrolled_courses
            ]
            lines.append(f"Total credits: {student.total_credits()}")
            text = "\n".join(lines)
        self.course_label.config(text=text)

    def clear_entries(self):
        for entry in self.entries.values():
            entry.delete(0, "end")

    # ---------- Button actions ----------

    def on_select(self, event=None):
        """Copy the selected student into the form."""
        student = self.selected_student()
        if student is not None:
            self.clear_entries()
            for field, entry in self.entries.items():
                entry.insert(0, str(getattr(student, field)))
        self.show_courses()

    def clear_form(self):
        self.table.selection_set(())
        self.clear_entries()
        self.show_courses()

    def add_student(self):
        try:
            student_id, name, email, age, gpa = self.read_form()
            if student_id in self.students:
                raise ValueError("This student ID already exists.")
        except ValueError as err:
            messagebox.showerror("Invalid data", str(err))
            return
        student = Student(student_id, name, email, age)
        student.gpa = gpa
        self.students[student_id] = student
        self.refresh(student_id)

    def update_student(self):
        student = self.require_selection()
        if student is None:
            return
        try:
            student_id, name, email, age, gpa = self.read_form()
            if student_id != student.student_id:
                raise ValueError("The student ID cannot be changed.")
        except ValueError as err:
            messagebox.showerror("Invalid data", str(err))
            return
        student.name = name
        student.email = email
        student.age = age
        student.gpa = gpa
        self.refresh(student_id)

    def delete_student(self):
        student = self.require_selection()
        if student is None:
            return
        if not messagebox.askyesno("Delete", f"Delete {student.name}?"):
            return
        for course in list(student.enrolled_courses):
            student.drop(course)  # Also removes the student from the course
        del self.students[student.student_id]
        self.refresh()
        self.clear_entries()

    def selected_course(self):
        code = self.course_box.get().split(" - ")[0]
        return self.courses[code]

    def enroll(self):
        student = self.require_selection()
        if student is not None:
            student.enroll(self.selected_course())
            self.refresh(student.student_id)

    def drop(self):
        student = self.require_selection()
        if student is not None:
            student.drop(self.selected_course())
            self.refresh(student.student_id)


if __name__ == "__main__":
    window = tk.Tk()
    StudentApp(window)
    window.mainloop()
