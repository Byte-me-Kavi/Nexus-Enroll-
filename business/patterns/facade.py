# FACADE PATTERN: Simplifies complex enrollment operations into a single interface
from business.patterns.singleton import NotificationSystem
import threading

# Facade Pattern - Provides simplified interface for enrollment operations
class EnrollmentFacade:
    # Singleton Pattern: Ensure only one facade instance exists
    _instance = None
    _lock = threading.Lock()
    
    # Singleton Pattern: Create single instance of facade
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance
    
    # Initialize facade with singleton pattern protection
    def __init__(self):
        if not hasattr(self, '_initialized'):
            self._initialized = True
            # Using Singleton pattern for notification system
            self.notification_system = NotificationSystem()
            # Thread-safe enrollment operations for race conditions
            self._enrollment_lock = threading.Lock()
    
    # Main enrollment method using Facade pattern to hide complexity
    def enroll_student(self, student, course):
        
        print(f"[ENROLLMENT] Attempting to enroll {student.name} in {course.code}")
        
        try:
            # Step 1: Prerequisite checking before enrollment
            if not self._check_prerequisites(student, course):
                reason = f"Prerequisites not met. Required: {', '.join(course.prerequisites)}"
                self.notification_system.notify_enrollment_failed(student, course, reason)
                return False
            
            # Step 2: Schedule conflict checking
            if not self._check_schedule_conflicts(student, course):
                reason = "Schedule conflict with existing enrolled courses"
                self.notification_system.notify_enrollment_failed(student, course, reason)
                return False
            
            # Critical section
            # Thread-safe enrollment operations
            with self._enrollment_lock:
                # Re-check capacity to prevent race conditions
                if not self._check_capacity(course):
                    
                    # Add to waitlist if course is full
                    self._add_to_waitlist(student, course)
                    reason = "Course is full. Added to waitlist."
                    self.notification_system.notify_enrollment_failed(student, course, reason)
                    return False
                
                # Check if student is already enrolled to this course
                if student in course.enrolled_students:
                    reason = "Student already enrolled in this course"
                    self.notification_system.notify_enrollment_failed(student, course, reason)
                    return False

                # All checks are passed so complete enrollment atomically
                self._complete_enrollment(student, course)
            
            # Notify success the of the enrollment
            self.notification_system.notify_enrollment_success(student, course)
            print(f"[SUCCESS] {student.name} successfully enrolled in {course.code}")
            return True
            
        except Exception as e:
            error_msg = f"Enrollment system error: {str(e)}"
            self.notification_system.notify_system_error(error_msg)
            return False
    
    def drop_student(self, student, course):
        """Drop student from course and handle waitlist"""
        print(f"[ENROLLMENT] Attempting to drop {student.name} from {course.code}")
        
        try:
            # Use lock for drop operations too
            with self._enrollment_lock:
                if student not in course.enrolled_students:
                    print(f"[ERROR] {student.name} is not enrolled in {course.code}")
                    return False
                
                # Remove student from course
                course.enrolled_students.remove(student)
                if hasattr(student, 'enrolled_courses') and course in student.enrolled_courses:
                    student.enrolled_courses.remove(course)
                if hasattr(student, 'current_semester_courses') and course in student.current_semester_courses:
                    student.current_semester_courses.remove(course)
                
                # Process waitlist when still holding the lock
                self._process_waitlist(course)
            
            # Notify instructor about the drop
            if course.instructor:
                self.notification_system.notify_course_dropped(course, student, course.instructor)
            
            print(f"[SUCCESS] {student.name} dropped from {course.code}")
            return True
            
        except Exception as e:
            error_msg = f"Drop system error: {str(e)}"
            self.notification_system.notify_system_error(error_msg)
            return False
    
    # Admin force enrollment bypassing all requirements
    def force_enroll_student(self, student, course, admin_override=False):
        print(f"[ADMIN OVERRIDE] Force enrolling {student.name} in {course.code}")
        
        try:
            if not admin_override:
                print("[ERROR] Force enrollment requires admin privileges")
                return False

            # Force enrollment should be also thread-safe
            with self._enrollment_lock:
                if student not in course.enrolled_students:
                    self._complete_enrollment(student, course)
            
            print(f"[SUCCESS] Admin force enrolled {student.name} in {course.code}")
            return True
            
        except Exception as e:
            error_msg = f"Force enrollment error: {str(e)}"
            self.notification_system.notify_system_error(error_msg)
            return False
    
    # Check if student has completed all prerequisites
    def _check_prerequisites(self, student, course):
        if not course.prerequisites:
            return True
        
        completed_course_codes = set(student.completed_courses.keys() if hasattr(student, 'completed_courses') else [])
        required_prereqs = set(course.prerequisites)
        
        missing_prereqs = required_prereqs - completed_course_codes
        if missing_prereqs:
            print(f"[VALIDATION] Missing prerequisites: {', '.join(missing_prereqs)}")
            return False
        
        print("[VALIDATION] Prerequisites check passed")
        return True
    
    # Check if course has available capacity
    def _check_capacity(self, course):
        current_enrollment = len(course.enrolled_students)
        available = current_enrollment < course.capacity
        
        print(f"[VALIDATION] Capacity check: {current_enrollment}/{course.capacity} - {'PASS' if available else 'FULL'}")
        return available
    
    # Check for time conflicts with student's current courses
    def _check_schedule_conflicts(self, student, course):
        if not course.schedule:
            print("[VALIDATION] No schedule specified - assuming no conflicts")
            return True
        
        enrolled_courses = getattr(student, 'enrolled_courses', []) + getattr(student, 'current_semester_courses', [])
        
        for enrolled_course in enrolled_courses:
            if hasattr(enrolled_course, 'schedule') and enrolled_course.schedule:
                # Check for time overlap
                for new_time in course.schedule:
                    for existing_time in enrolled_course.schedule:
                        if self._times_overlap(new_time, existing_time):
                            print(f"[VALIDATION] Schedule conflict: {course.code} conflicts with {enrolled_course.code}")
                            return False
        
        print("[VALIDATION] Schedule conflict check passed")
        return True
    
    # Check if two time slots overlap
    def _times_overlap(self, time1, time2):
        
        # Assuming time format is (day, start_time, end_time)
        if len(time1) >= 2 and len(time2) >= 2:
            day1, start1 = time1[0], time1[1]
            day2, start2 = time2[0], time2[1]
            
            # Same day check
            if day1 == day2:
                
                # time overlap check
                return start1 == start2
        return False
    
    # Complete the enrollment process called within lock
    def _complete_enrollment(self, student, course):
        course.enrolled_students.append(student)

        # Add to student's course lists
        if not hasattr(student, 'enrolled_courses'):
            student.enrolled_courses = []
        if not hasattr(student, 'current_semester_courses'):
            student.current_semester_courses = []
            
        if course not in student.enrolled_courses:
            student.enrolled_courses.append(course)
        if course not in student.current_semester_courses:
            student.current_semester_courses.append(course)
    
     # Add student to course waitlist called within lock
    def _add_to_waitlist(self, student, course):
        # Ensure waitlist exists
        if not hasattr(course, 'waitlisted_students'):
            course.waitlisted_students = []
        if not hasattr(student, 'waitlisted_courses'):
            student.waitlisted_courses = []
            
        if student not in course.waitlisted_students:
            course.waitlisted_students.append(student)
            student.waitlisted_courses.append(course)
            print(f"[WAITLIST] {student.name} added to waitlist for {course.code}")
    
    # Process waitlist when a spot becomes available called within lock
    def _process_waitlist(self, course):
        if (hasattr(course, 'waitlisted_students') and 
            course.waitlisted_students and 
            len(course.enrolled_students) < course.capacity):
            
            next_student = course.waitlisted_students.pop(0)
            if hasattr(next_student, 'waitlisted_courses') and course in next_student.waitlisted_courses:
                next_student.waitlisted_courses.remove(course)
            
            # Complete enrollment for waitlisted student
            self._complete_enrollment(next_student, course)
            
            # Notify about waitlist enrollment 
            print(f"[WAITLIST] {next_student.name} enrolled from waitlist into {course.code}")
            self.notification_system.notify_waitlist_available(course, next_student)


class UniversityFacade:
    def __init__(self, admin_service, enrollment_service):
        self.admin_service = admin_service
        self.enrollment_service = enrollment_service

    def course_summary(self, courses):
        print("[FACADE REPORT] Courses overview:")
        for c in courses:
            print(f"{c.name} ({c.code}): {len(c.enrolled_students)}/{c.capacity} students enrolled")

    def student_progress(self, student):
        print(f"[FACADE REPORT] Academic progress for {student.name}:")
        completed_courses = getattr(student, 'completed_courses', {})
        for code, grade in completed_courses.items():
            print(f"  - {code}: {grade}")
