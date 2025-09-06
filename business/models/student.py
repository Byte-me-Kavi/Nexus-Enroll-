# Student Model: Core entity representing a student in the enrollment system
class Student:
    def __init__(self, student_id, name, email, contact=""):
        # Validate required parameters
        if not student_id or student_id <= 0:
            raise ValueError("Student ID must be a positive integer")
        if not name or not isinstance(name, str) or name.strip() == "":
            raise ValueError("Student name cannot be empty")
        if not email or not isinstance(email, str) or email.strip() == "" or "@" not in email:
            raise ValueError("Valid email address is required")
        
        self.id = student_id
        self.name = name.strip()
        self.email = email.strip().lower()
        self.contact = contact.strip() if contact else ""
        # Course tracking lists for enrollment system
        self.enrolled_courses = []              
        self.current_semester_courses = []      # Current semester courses
        self.completed_courses = {}             # course_code: grade mapping
        self.waitlisted_courses = []            # Courses student is waitlisted for
        print(f"[INFO] Student created: {self.name} (ID: {self.id})")

    def __repr__(self):
        return f"<Student {self.id}: {self.name}>"
