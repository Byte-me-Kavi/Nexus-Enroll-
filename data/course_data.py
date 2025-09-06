from business.patterns.factory import Factory
from data.faculty_data import get_faculty_by_id

# in-memory store for Faculty objects as instructors
courses = [
    Factory.create_course(
        code="CS101", 
        name="Software Architecture", 
        instructor="Dr.Shamila Sandeepa", 
        capacity=30, 
        semester="2", 
        department="CS",
        description="Introduction to software architecture principles",
        schedule=[("Monday", "09:00", "10:30"), ("Wednesday", "09:00", "10:30")],
        prerequisites=[],
        location="E401",
        credits=3
    ),
    Factory.create_course(
        code="CS102", 
        name="DSA", 
        instructor="Dr.Akash Sandeepa", 
        capacity=25, 
        semester="1", 
        department="CS",
        description="Study of data structures and algorithms",
        schedule=[("Tuesday", "14:00", "15:30"), ("Thursday", "14:00", "15:30")],
        prerequisites=["CS101"],
        location="S104",
        credits=3
    ),
    Factory.create_course(
        code="CS103", 
        name="Group Project", 
        instructor="Dr. A.S.S Nadith", 
        capacity=40, 
        semester="1", 
        department="MATH",
        description="Collaborative group project work",
        schedule=[("Monday", "11:00", "12:30"), ("Wednesday", "11:00", "12:30"), ("Friday", "11:00", "12:30")],
        prerequisites=[],
        location="E401",
        credits=4
    ),
]

def get_all_courses():
    return courses

def get_course_by_code(code):
    for c in courses:
        if c.code == code:
            return c
    return None

def add_course(course):
    courses.append(course)
    print(f"[DATA] Course added: {course.name} ({course.code})")

def remove_course(code):
    global courses
    courses = [c for c in courses if c.code != code]
    print(f"[DATA] Course with code {code} removed.")

def get_courses_by_department_and_instructor(department, instructor_id, semester=None):
    """Return courses matching department and instructor id (optional semester)."""
    results = []
    for c in courses:  # assumes `courses` list exists in this module
        dept = getattr(c, "department", "") or ""
        instr = getattr(c, "instructor", None)
        if dept.lower() == department.lower() and instr and getattr(instr, "id", None) == instructor_id:
            if semester is None or getattr(c, "semester", None) == semester:
                results.append(c)
    return results
