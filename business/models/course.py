# Course Model: Represents a course offering with comprehensive enrollment management
class Course:
    def __init__(self, code, name, instructor=None, capacity=30, description="", semester=None, department=None, location="TBA", schedule=None, credits=3, prerequisites=None):
        # Validate required parameters
        if not code or not isinstance(code, str) or code.strip() == "":
            raise ValueError("Course code cannot be empty")
        if not name or not isinstance(name, str) or name.strip() == "":
            raise ValueError("Course name cannot be empty")
        if capacity is not None and (not isinstance(capacity, int) or capacity < 0):
            raise ValueError("Course capacity must be a non-negative integer")
        if credits is not None and (not isinstance(credits, int) or credits < 0):
            raise ValueError("Course credits must be a non-negative integer")
        
        self.code = code.strip().upper()
        self.name = name.strip()
        self.instructor = instructor
        self.capacity = capacity if capacity is not None else 30
        self.description = description.strip() if description else ""
        self.semester = semester
        self.department = department
        self.location = location.strip() if location else "TBA"
        self.schedule = schedule or []
        self.credits = credits if credits is not None else 3
        self.prerequisites = prerequisites or []
        
        # Enrollment tracking lists
        self.enrolled_students = []        
        self.waitlisted_students = []      # Students waiting for enrollment
        print(f"[INFO] Course created: {self.name} ({self.code})")

    def __repr__(self):
        return f"<Course {self.code}: {self.name}>"
