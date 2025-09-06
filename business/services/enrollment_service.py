# ENROLLMENT SERVICE: Business logic for course enrollment using Facade pattern
from business.models.enrollment import Enrollment

# Service Layer - Handles enrollment business logic with notification integration
class EnrollmentService:
    # Observer pattern integration for notifications
    def __init__(self, notification_service):
        self.notification_service = notification_service
        self.enrollments = []  # Central enrollment tracking

    # method with validation and business rules
    def add_course(self, student, course):
        # 1. Duplicate enrollment prevention
        for e in self.enrollments:
            if e.student == student and e.course == course and e.status == "Confirmed":
                print(f"[WARN] {student.name} already enrolled in {course.name}")
                return False

        # 2. Prerequisite validation business rule
        # completed courses is mapped to course_code -> grade
        missing = [pre for pre in course.prerequisites if pre not in student.completed_courses.keys()]
        if missing:
            print(f"[ERROR] Cannot enroll {student.name} in {course.name}, missing prerequisites: {missing}")
            return False

        # 3. Capacity management business rule
        if len(course.enrolled_students) >= course.capacity:
            print(f"[ERROR] Cannot enroll {student.name} in {course.name}, course full")
            return False

        # 4. Check schedule conflicts
        # Compare course schedule to student's currently enrolled schedules
        student_enrolled_courses = getattr(student, 'enrolled_courses', [])
        for enrolled_course in student_enrolled_courses:
            for day_time in course.schedule:
                if day_time in getattr(enrolled_course, 'schedule', []):
                    print(f"[ERROR] Cannot enroll {student.name} in {course.name}, schedule conflict with {enrolled_course.code}")
                    return False

        # 5. Enroll
        enrollment = Enrollment(student, course)
        enrollment.status = "Confirmed"
        self.enrollments.append(enrollment)
        if student not in course.enrolled_students:
            course.enrolled_students.append(student)
        
        # ensure student's enrolled_courses list is updated
        if not hasattr(student, 'enrolled_courses'):
            student.enrolled_courses = []
        if course not in student.enrolled_courses:
            student.enrolled_courses.append(course)
        print(f"[SUCCESS] {student.name} enrolled in {course.name}")

        # 6. Notify student
        self.notification_service.notify(f"{student.name} enrolled in {course.name}")
        return True

    def drop_course(self, student, course):
        found = False
        for e in self.enrollments:
            if e.student == student and e.course == course and e.status == "Confirmed":
                e.status = "Dropped"
                course.enrolled_students.remove(student)
                print(f"[ACTION] {student.name} dropped {course.name}")
                self.notification_service.notify(f"{student.name} dropped {course.name}")
                found = True
                break
        if not found:
            print(f"[WARN] {student.name} is not enrolled in {course.name}")
