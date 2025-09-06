# FACULTY SERVICE - Business logic for faculty operations with Singleton notification
from data.faculty_data import get_all_faculty, get_faculty_by_id
from data.course_data import get_course_by_code, get_all_courses
from data.student_data import get_student_by_id
from business.patterns.singleton import NotificationSystem
from business.patterns.observer import ServiceNotifier
from business.models.faculty import Faculty
from business.models.course import Course


class FacultyService:
    """Service Layer: Faculty management with Singleton notification system"""
    def __init__(self):
        # Using Singleton pattern for consistent notification system
        self.notification_system = NotificationSystem.get_instance()
        
        # Observer Pattern: Register service as an observer (SOLID: Single Responsibility)
        self.service_observer = ServiceNotifier("FacultyService")
        self.notification_system.add_observer(self.service_observer)

    def authenticate_faculty(self, faculty_id):
        """Faculty authentication service method"""
        try:
            faculty_id = int(faculty_id)
            faculty = get_faculty_by_id(faculty_id)
            if faculty:
                print(f"[INFO] Welcome {faculty.name}!")
                return faculty
            else:
                print(f"[ERROR] Faculty with ID {faculty_id} not found")
                return None
        except ValueError:
            print("[ERROR] Invalid faculty ID format")
            return None

    def get_faculty_courses(self, faculty):
        """Get all courses in the faculty member's department"""
        all_courses = get_all_courses()
        faculty_courses = []
        
        # Match courses by department - faculty name represents their department
        faculty_department = faculty.name.upper()  # CS, MATH, etc.
        
        for course in all_courses:
            if hasattr(course, 'department') and course.department:
                course_department = course.department.upper()
                if course_department == faculty_department:
                    faculty_courses.append(course)
        
        return faculty_courses

    def view_my_courses(self, faculty):
        """Display all courses taught by the faculty member"""
        courses = self.get_faculty_courses(faculty)
        
        if not courses:
            print(f"[INFO] {faculty.name} is not assigned to teach any courses this semester")
            return courses
        
        print(f"[COURSES] {faculty.name}'s Courses:")
        for course in courses:
            enrolled_count = len(course.enrolled_students) if course.enrolled_students else 0
            waitlist_count = len(course.waitlisted_students) if course.waitlisted_students else 0
            
            print(f"  {course.code} - {course.name}")
            print(f"    Enrolled: {enrolled_count}/{course.capacity}")
            print(f"    Waitlisted: {waitlist_count}")
            print(f"    Location: {course.location}")
            print(f"    Schedule: {course.schedule}")
            print(f"    Credits: {course.credits}")
            print()
        
        return courses

    # View detailed roster for a specific course
    def view_course_roster(self, faculty, course_code):
        course = get_course_by_code(course_code)
        if not course:
            print(f"[ERROR] Course {course_code} not found")
            return None
        
        # Verify faculty can access this course (same department)
        faculty_department = faculty.name.upper()
        course_department = getattr(course, 'department', '').upper()
        
        if course_department != faculty_department:
            print(f"[ERROR] You are not authorized to view roster for {course_code} (different department)")
            return None
        
        print(f"[ROSTER] {course.code} - {course.name}")
        print(f"Instructor: {faculty.name}")
        print(f"Capacity: {len(course.enrolled_students) if course.enrolled_students else 0}/{course.capacity}")
        print()
        
        if course.enrolled_students:
            print("Enrolled Students:")
            for i, student in enumerate(course.enrolled_students, 1):
                grade = course.grades.get(student.id, 'Not Assigned') if hasattr(course, 'grades') and course.grades else 'Not Assigned'
                print(f"  {i}. {student.name} (ID: {student.id})")
                print(f"     Email: {student.email}")
                print(f"     Contact: {student.contact}")
                print(f"     Grade: {grade}")
                print()
        else:
            print("No students currently enrolled")
        
        if hasattr(course, 'waitlisted_students') and course.waitlisted_students:
            print("Waitlisted Students:")
            for i, student in enumerate(course.waitlisted_students, 1):
                print(f"  {i}. {student.name} (ID: {student.id})")
                print(f"     Email: {student.email}")
                print()
        
        return course

    def submit_grade(self, faculty, course_code, student_id, grade):
        """Submit grade for a student in a course"""
        try:
            student_id = int(student_id)
        except ValueError:
            print("[ERROR] Invalid student ID format")
            return False
        
        course = get_course_by_code(course_code)
        if not course:
            print(f"[ERROR] Course {course_code} not found")
            return False
        
        # Verify faculty can submit grades for this course (same department)
        faculty_department = faculty.name.upper()
        course_department = getattr(course, 'department', '').upper()
        
        if course_department != faculty_department:
            print(f"[ERROR] You are not authorized to submit grades for {course_code} (different department)")
            return False
        
        # Find student in enrolled students
        student = None
        for enrolled_student in course.enrolled_students:
            if enrolled_student.id == student_id:
                student = enrolled_student
                break
        
        if not student:
            print(f"[ERROR] Student ID {student_id} is not enrolled in {course_code}")
            return False
        
        # Validate grade
        valid_grades = ['A+','A', 'A-', 'B+', 'B', 'B-', 'C+', 'C', 'C-', 'D+', 'D', 'F']
        if grade.upper() not in valid_grades:
            print(f"[ERROR] Invalid grade '{grade}'. Valid grades: {', '.join(valid_grades)}")
            return False
        
        # Initialize grades dictionary if it doesn't exist
        if not hasattr(course, 'grades') or course.grades is None:
            course.grades = {}
        
        # Submit grade
        course.grades[student_id] = grade.upper()
        
        print(f"[SUCCESS] Grade '{grade.upper()}' submitted for {student.name} in {course.code}")
        
        # Send notification to student
        self.notification_system.notify_grade_posted(student, course, grade.upper())
        
        return True

    def view_student_grades(self, faculty, course_code):
        """View all grades for students in a course"""
        course = get_course_by_code(course_code)
        if not course:
            print(f"[ERROR] Course {course_code} not found")
            return
        
        # Verify faculty can view grades for this course (same department)
        faculty_department = faculty.name.upper()
        course_department = getattr(course, 'department', '').upper()
        
        if course_department != faculty_department:
            print(f"[ERROR] You are not authorized to view grades for {course_code} (different department)")
            return
        
        print(f"[GRADES] Grade Summary for {course.code} - {course.name}")
        print(f"Instructor: {course.instructor}")
        print()
        
        if not course.enrolled_students:
            print("No students enrolled in this course")
            return
        
        grades_dict = getattr(course, 'grades', {}) or {}
        
        for student in course.enrolled_students:
            grade = grades_dict.get(student.id, 'Not Assigned')
            print(f"{student.name} (ID: {student.id}): {grade}")

    def request_course_change(self, faculty, course_code, change_type, new_value):
        """Submit a request to change course information"""
        course = get_course_by_code(course_code)
        if not course:
            print(f"[ERROR] Course {course_code} not found")
            return False
        
        # Verify faculty can request changes for this course (same department)
        faculty_department = faculty.name.upper()
        course_department = getattr(course, 'department', '').upper()
        
        if course_department != faculty_department:
            print(f"[ERROR] You are not authorized to request changes for {course_code} (different department)")
            return False
        
        # Create change request
        change_request = {
            'course_code': course_code,
            'faculty_id': faculty.id,
            'faculty_name': faculty.name,
            'change_type': change_type,
            'current_value': self._get_current_value(course, change_type),
            'requested_value': new_value,
            'status': 'Pending'
        }
        
        # Add to faculty's pending requests
        if not hasattr(faculty, 'pending_requests'):
            faculty.pending_requests = []
        faculty.pending_requests.append(change_request)
        
        print(f"[SUCCESS] Course change request submitted for {course_code}")
        print(f"Request Type: {change_type}")
        print(f"Requested Change: {new_value}")
        print(f"Status: Pending Admin Approval")
        
        # Notify admin about the request
        self.notification_system.notify_course_change_request(faculty, course, change_type, new_value)
        
        return True

    def _get_current_value(self, course, change_type):
        """Get current value for the field being changed"""
        if change_type.lower() == 'description':
            return getattr(course, 'description', 'N/A')
        elif change_type.lower() == 'prerequisites':
            prereqs = getattr(course, 'prerequisites', [])
            return ', '.join(prereqs) if prereqs else 'None'
        elif change_type.lower() == 'capacity':
            return str(getattr(course, 'capacity', 'N/A'))
        elif change_type.lower() == 'schedule':
            return getattr(course, 'schedule', 'N/A')
        elif change_type.lower() == 'location':
            return getattr(course, 'location', 'N/A')
        else:
            return 'N/A'

    def view_pending_requests(self, faculty):
        """View all pending course change requests for the faculty"""
        if not hasattr(faculty, 'pending_requests') or not faculty.pending_requests:
            print(f"[INFO] {faculty.name} has no pending course change requests")
            return
        
        print(f"[REQUESTS] {faculty.name}'s Pending Course Change Requests:")
        for i, request in enumerate(faculty.pending_requests, 1):
            print(f"  {i}. Course: {request['course_code']}")
            print(f"     Change Type: {request['change_type']}")
            print(f"     Current: {request['current_value']}")
            print(f"     Requested: {request['requested_value']}")
            print(f"     Status: {request['status']}")
            print()

    def display_faculty_statistics(self, faculty):
        """Display comprehensive statistics for the faculty member"""
        courses = self.get_faculty_courses(faculty)
        
        if not courses:
            print(f"[STATS] {faculty.name} - No courses assigned this semester")
            return
        
        total_enrolled = sum(len(course.enrolled_students) if course.enrolled_students else 0 for course in courses)
        total_waitlisted = sum(len(course.waitlisted_students) if hasattr(course, 'waitlisted_students') and course.waitlisted_students else 0 for course in courses)
        total_capacity = sum(course.capacity for course in courses)
        
        print(f"[STATS] {faculty.name}'s Teaching Statistics:")
        print(f"  Courses Teaching: {len(courses)}")
        print(f"  Total Students Enrolled: {total_enrolled}")
        print(f"  Total Students Waitlisted: {total_waitlisted}")
        print(f"  Total Capacity: {total_capacity}")
        print(f"  Utilization Rate: {(total_enrolled/total_capacity*100):.1f}%" if total_capacity > 0 else "  Utilization Rate: N/A")
        
        pending_requests = len(faculty.pending_requests) if hasattr(faculty, 'pending_requests') and faculty.pending_requests else 0
        print(f"  Pending Change Requests: {pending_requests}")
