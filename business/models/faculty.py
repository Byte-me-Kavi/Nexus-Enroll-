# Faculty Model: Represents a faculty member managing courses
class Faculty:
    def __init__(self, faculty_id, name, email, contact=""):
        self.id = faculty_id
        self.name = name
        self.email = email
        self.contact = contact
        
        # Course management attributes
        self.courses = []               # Courses taught by this faculty
        self.active = True              # Faculty active status
        self.pending_requests = []      # Course change/enrollment requests
        print(f"[INFO] Faculty created: {self.name} (ID: {self.id})")

    def __repr__(self):
        return f"Faculty(id = {self.id}, name = {self.name})"
