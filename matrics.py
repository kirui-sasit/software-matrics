# Refactored University Course Registration System
from datetime import datetime
from typing import Dict, List, Optional


class Person:
    def __init__(self, person_id: str, name: str, email: str, phone: Optional[str] = None):
        self.person_id = person_id
        self.name = name
        self.email = email
        self.phone = phone
        self.role = None

    def display_info(self) -> str:
        return f"ID: {self.person_id}, Name: {self.name}, Email: {self.email}, Phone: {self.phone}"

    def update_contact(self, email: str, phone: Optional[str]) -> None:
        self.email = email
        self.phone = phone


class Student(Person):
    def __init__(self, student_id: str, name: str, email: str, phone: Optional[str] = None):
        super().__init__(student_id, name, email, phone)
        self.role = "Student"
        self.enrolled_course_codes: List[str] = []
        self.grades: Dict[str, str] = {}        # course_code -> grade ('A','B',..)
        self.attendance: Dict[str, List[bool]] = {}  # course_code -> list of attendance booleans
        self.last_login = datetime.now()

    # keep registration data simple: store course codes only for low coupling
    def add_course_code(self, course_code: str) -> None:
        if course_code not in self.enrolled_course_codes:
            self.enrolled_course_codes.append(course_code)

    # separated: compute GPA alone
    def compute_gpa(self) -> float:
        if not self.grades:
            return 0.0
        total_points = 0.0
        grade_map = {"A": 4.0, "B": 3.0, "C": 2.0, "D": 1.0, "E": 0.0}
        for grade in self.grades.values():
            total_points += grade_map.get(grade, 0.0)
        gpa = round(total_points / len(self.grades), 2)
        return gpa

    # separated: compute average attendance
    def compute_average_attendance(self) -> float:
        if not self.attendance:
            return 0.0
        total_rate = 0.0
        for records in self.attendance.values():
            if not records:
                continue
            attended = sum(1 for r in records if r)
            total_rate += (attended / len(records)) * 100.0
        avg_attendance = total_rate / len(self.attendance) if self.attendance else 0.0
        return round(avg_attendance, 1)

    # small method: produce a short summary string (easy to test)
    def performance_summary(self) -> str:
        gpa = self.compute_gpa()
        avg_att = self.compute_average_attendance()
        if gpa >= 3.5 and avg_att >= 90:
            status = "Excellent performance!"
        elif gpa < 2.0 or avg_att < 60:
            status = "Warning: Poor performance"
        else:
            status = "Satisfactory"
        return f"GPA: {gpa}, Attendance: {avg_att}%, Status: {status}"

    # convenience method for display
    def display_performance(self) -> None:
        print(self.performance_summary())


class Course:
    def __init__(self, code: str, title: str, credit_hours: int, lecturer: Optional["Lecturer"] = None):
        self.code = code
        self.title = title
        self.credit_hours = credit_hours
        self.lecturer = lecturer
        # store enrolled students by student_id to keep coupling low
        self.enrolled_students: List[str] = []

    def assign_lecturer(self, lecturer: "Lecturer") -> None:
        self.lecturer = lecturer
        if lecturer and self.code not in lecturer.courses_taught:
            lecturer.courses_taught.append(self.code)

    def enroll_student(self, student: Student) -> None:
        if student.person_id not in self.enrolled_students:
            self.enrolled_students.append(student.person_id)
            student.add_course_code(self.code)

    def display_info(self) -> str:
        lecturer_name = self.lecturer.name if self.lecturer else "TBA"
        return f"{self.code}: {self.title} ({self.credit_hours} credits) - Lecturer: {lecturer_name}"


class Lecturer(Person):
    def __init__(self, lecturer_id: str, name: str, email: str, phone: Optional[str] = None, department: Optional[str] = None):
        super().__init__(lecturer_id, name, email, phone)
        self.role = "Lecturer"
        self.department = department
        self.courses_taught: List[str] = []

    def add_course(self, course_code: str) -> None:
        if course_code not in self.courses_taught:
            self.courses_taught.append(course_code)


if __name__ == "__main__":
    # quick smoke demo so running the file produces predictable output
    lecturer = Lecturer("L001", "Dr. Smith", "dr.smith@example.edu", "555-0100", "Computer Science")
    course = Course("CS101", "Intro to Computer Science", 3, lecturer)
    student = Student("S001", "Alice", "alice@example.com")
    course.enroll_student(student)
    print(course.display_info())
    print(student.display_info())
    print(lecturer.display_info())
    print(student.performance_summary())