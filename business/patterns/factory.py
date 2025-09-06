# FACTORY PATTERN: Centralizes object creation logic for different user types
from business.models.student import Student
from business.models.faculty import Faculty
from business.models.admin import Admin
from business.models.course import Course

# Factory Pattern - Creates user object based on type
class Factory:
    @staticmethod
    def create_user(user_type, id, name, email, contact=""):
        if user_type == "student":
            from data.student_data import add_student, get_student_by_id
            new_student = Student(id, name, email, contact)
            try:
                # get via data layer if not already present
                if not get_student_by_id(id):
                    add_student(new_student)
            except Exception:
                pass
            return new_student
        elif user_type == "faculty":
            from data.faculty_data import add_faculty, get_faculty_by_id
            new_faculty = Faculty(id, name, email, contact)
            try:
                if not get_faculty_by_id(id):
                    add_faculty(new_faculty)
            except Exception:
                pass
            return new_faculty
        elif user_type == "admin":
            from data.admin_data import add_admin, get_admin_by_id
            new_admin = Admin(id, name, email, contact)
            try:
                if not get_admin_by_id(id):
                    add_admin(new_admin)
            except Exception:
                pass
            return new_admin
        else:
            raise ValueError("[ERROR] Unknown user type")

    # create the course instance
    @staticmethod
    def create_course(code, name, instructor=None, department=None, capacity=30, semester=None, description="", schedule=None, prerequisites=None, location="", credits=3):
        # Create course with proper parameter order to match Course constructor
        course = Course(
            code=code,
            name=name,
            instructor=instructor,
            capacity=capacity,
            description=description,
            semester=semester,
            department=department,
            location=location,
            schedule=schedule,
            credits=credits,
            prerequisites=prerequisites
        )

        # if instructor is a Faculty object, register the course on the faculty
        try:
            if instructor is not None and hasattr(instructor, 'courses'):
                instructor.courses.append(course)
        except Exception:
            
            # don't fail course creation if instructor object is unexpected
            pass
        # via data layer if available
        try:
            from data.course_data import get_course_by_code, add_course
            if not get_course_by_code(code):
                add_course(course)
        except Exception:
            pass
        return course