# Singleton Pattern - Global notification system with single instance
class NotificationSystem:
    _instance = None
    _initialized = False

    # Singleton implementation: only one instance allowed
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(NotificationSystem, cls).__new__(cls)
        return cls._instance

    # Observer pattern integration
    def __init__(self):
        if not NotificationSystem._initialized:
            self.observers = []         # List of notification observers
            self.notifications = []     # Global notification storage
            NotificationSystem._initialized = True
            print("[SYSTEM] Notification System initialized")

    @classmethod
    # Singleton access returns the single instance
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    # Observer Pattern Integration: Add observer to receive notifications
    def add_observer(self, observer):
        if observer not in self.observers:
            self.observers.append(observer)
            print(f"[NOTIFICATION] Observer {observer.__class__.__name__} added")

    # Observer Pattern Integration: Remove observer from notification list
    def remove_observer(self, observer):
        if observer in self.observers:
            self.observers.remove(observer)
            print(f"[NOTIFICATION] Observer {observer.__class__.__name__} removed")

    # Observer Pattern Integration: Send notification to all observers
    def _notify_observers(self, message):
        for observer in self.observers:
            if hasattr(observer, 'update'):
                observer.update(message)

    # Send notification to all observers (core of Observer pattern)
    def notify_all(self, notification_type, message, recipient=None):
        notification = {
            'type': notification_type,
            'message': message,
            'recipient': recipient,
            'timestamp': self._get_timestamp()
        }
        self.notifications.append(notification)
        
        full_message = f"[NOTIFICATION] {notification_type}: {message}"
        print(full_message)
        
        # Observer Pattern: Notify all subscribed observers
        self._notify_observers(full_message)

    # Generic send_notification method for direct notifications
    def send_notification(self, recipient, message, notification_type="GENERAL"):
        """Send a notification to a specific recipient"""
        notification = {
            'type': notification_type,
            'message': message,
            'recipient': recipient,
            'timestamp': self._get_timestamp()
        }
        self.notifications.append(notification)
        
        full_message = f"[NOTIFICATION] {notification_type}: {message}"
        print(full_message)
        
        # Observer Pattern: Notify all subscribed observers
        self._notify_observers(full_message)

    # Notify student when waitlisted course becomes available
    def notify_waitlist_available(self, course, student):
        message = f"Course {course.code} - {course.name} is now available! You can register."
        self.notify_all("WAITLIST_AVAILABLE", message, student)

    # Notify instructor when student drops their course
    def notify_course_dropped(self, course, student, instructor):
        message = f"Student {student.name} (ID: {student.id}) has dropped your course {course.code}"
        self.notify_all("COURSE_DROPPED", message, instructor)

    # Notify about system errors
    def notify_system_error(self, error_message):
        self.notify_all("SYSTEM_ERROR", error_message)

    def notify_register_success(self, student):
        message = f"Successfully registered student {student.name} (ID: {student.id})"
        self.notify_all("REGISTER_SUCCESS", message, student)
    
    # Notify successful enrollment
    def notify_enrollment_success(self, student, course):
        message = f"Successfully enrolled {student.name} in {course.code} - {course.name}"
        self.notify_all("ENROLLMENT_SUCCESS", message, student)

    # Notify failed enrollment with reason
    def notify_enrollment_failed(self, student, course, reason):
        message = f"Failed to enroll {student.name} in {course.code}: {reason}"
        self.notify_all("ENROLLMENT_FAILED", message, student)

    # Notify student when grade is posted
    def notify_grade_posted(self, student, course, grade):
        message = f"Grade posted for {course.code} - {course.name}: {grade}"
        self.notify_all("GRADE_POSTED", message, student)

    # Notify admin about course change request
    def notify_course_change_request(self, faculty, course, change_type, new_value):
        message = f"Course change request from {faculty.name} for {course.code}: {change_type} → {new_value}"
        self.notify_all("COURSE_CHANGE_REQUEST", message)

    # Get all notifications for specific recipient
    def get_notifications(self, recipient=None):
        if recipient:
            return [n for n in self.notifications if n['recipient'] == recipient]
        return self.notifications

    # Get current timestamp for notifications
    def _get_timestamp(self):
        import datetime
        return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


# Observer Pattern: Concrete observer for student notifications
class StudentNotifier:
    # Handle student-related notifications (like enrollment, waitlist)
    def update(self, notification):
        if notification['type'] in ['WAITLIST_AVAILABLE', 'ENROLLMENT_SUCCESS', 'ENROLLMENT_FAILED']:
            print(f"[STUDENT NOTIFICATION] {notification['message']}")

# Observer Pattern: Concrete observer for instructor notifications
class InstructorNotifier:
    def update(self, notification):
        # Handle instructor-related notifications (like course drops)
        if notification['type'] == 'COURSE_DROPPED':
            print(f"[INSTRUCTOR NOTIFICATION] {notification['message']}")


# Observer Pattern: Concrete observer for system-wide notifications
class SystemNotifier:
    def update(self, notification):
        # Handle system error notifications
        if notification['type'] == 'SYSTEM_ERROR':
            print(f"[SYSTEM ERROR] {notification['message']}")
