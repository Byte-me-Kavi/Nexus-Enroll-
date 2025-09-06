# business/models/enrollment.py
class Enrollment:
    def __init__(self, student, course):
        self.student = student
        self.course = course
        self.status = "Pending"  # Pending, Confirmed, Dropped
        print(f"[INFO] Enrollment object created: {student.name} -> {course.name}")

    def __repr__(self):
        return f"Enrollment(student = {self.student.name}, course = {self.course.name}, status = {self.status})"
