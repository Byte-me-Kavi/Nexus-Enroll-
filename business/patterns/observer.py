# OBSERVER PATTERN - Manages notification subscriptions and updates
class Observer:
    # Observer Pattern Interface - update method for notifications
    def update(self, message):
        """Receive and process notification messages"""
        pass

# Simple logging observer that prints all notifications
class SystemLogger(Observer):
    def __init__(self, name="SystemLogger"):
        self.name = name

    def update(self, message):
        print(f"[LOG-{self.name}] {message}")

# Observer for service-specific notifications
class ServiceNotifier(Observer):
    def __init__(self, service_name):
        self.service_name = service_name

    def update(self, message):
        print(f"[SERVICE-{self.service_name}] Received: {message}")

# Observer for student notifications - Handles student-specific notifications
class StudentNotifier(Observer):
    def __init__(self, student):
        self.student = student

    def update(self, message):
        print(f"[NOTIFY-{self.student.name}] {message}")

# Observer for faculty notifications
class FacultyNotifier(Observer):
    def __init__(self, faculty):
        self.faculty = faculty

    def update(self, message):
        print(f"[FACULTY-{self.faculty.name}] {message}")

# Observer for admin notifications
class AdminNotifier(Observer):
    def __init__(self, admin):
        self.admin = admin

    def update(self, message):
        print(f"[ADMIN-{self.admin.name}] {message}")
