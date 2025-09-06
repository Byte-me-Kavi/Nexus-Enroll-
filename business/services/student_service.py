from data.student_data import get_all_students, get_student_by_id, add_student, remove_student       
from data.course_data import get_course_by_code, get_all_courses
from business.patterns.singleton import NotificationSystem
from business.patterns.facade import EnrollmentFacade
from business.patterns.factory import Factory
from business.patterns.observer import ServiceNotifier

class StudentService:
    def __init__(self, notifier=None):
        # Initialize with singleton notification system and enrollment facade
        self.notifier = notifier or NotificationSystem()
        self.enrollment_facade = EnrollmentFacade()
        
        # Observer Pattern: Register service as an observer 
        self.service_observer = ServiceNotifier("StudentService")
        self.notifier.add_observer(self.service_observer)

    def register_new_student(self, student_id, name, email, contact=""):
        # Register a new student if ID not already taken
        if get_student_by_id(student_id):
            print(f"[ERROR] Student ID {student_id} already exists")
            return None
        
        new_student = Factory.create_user("student", student_id, name, email, contact)
        self.notifier.send_notification(new_student, "Welcome to NexusEnroll!")
        return new_student

    def browse_all_courses(self, student):
        # Show all available courses to student
        courses = get_all_courses()
        if not courses:
            print("[INFO] No courses available yet.")
            return []
        
        print(f"[INFO] {student.name} is browsing all courses:")
        self._display_courses(courses)
        return courses

    def search_courses_by_department(self, student, department):
        # Filter courses by department name
        courses = get_all_courses()
        filtered = [c for c in courses if c.department and c.department.lower() == department.lower()]
        
        if not filtered:
            print(f"[INFO] No courses found in department: {department}")
            return []
            
        print(f"[INFO] {student.name} searching courses in {department}:")
        self._display_courses(filtered)
        return filtered

    def search_courses_by_code(self, student, course_code):
        # Find specific course by code
        course = get_course_by_code(course_code)
        if not course:
            print(f"[INFO] Course {course_code} not found")
            return []
            
        print(f"[INFO] {student.name} found course:")
        self._display_courses([course])
        return [course]

    def search_courses_by_keyword(self, student, keyword):
        # Search course names and descriptions for keyword
        courses = get_all_courses()
        keyword_lower = keyword.lower()
        filtered = [c for c in courses if 
                   keyword_lower in c.name.lower() or 
                   keyword_lower in c.description.lower()]
        
        if not filtered:
            print(f"[INFO] No courses found with keyword: {keyword}")
            return []
            
        print(f"[INFO] {student.name} searching courses with keyword '{keyword}':")
        self._display_courses(filtered)
        return filtered

    def search_courses_by_instructor(self, student, instructor_name):
        # Find courses taught by specific instructor
        courses = get_all_courses()
        instructor_lower = instructor_name.lower()
        
        filtered = []
        for c in courses:
            if c.instructor:
                # Handle both string and object instructors
                if hasattr(c.instructor, 'name'):
                    instructor_str = c.instructor.name.lower()
                else:
                    instructor_str = str(c.instructor).lower()
                
                if instructor_lower in instructor_str:
                    filtered.append(c)
        
        if not filtered:
            print(f"[INFO] No courses found with instructor: {instructor_name}")
            return []
            
        print(f"[INFO] {student.name} searching courses by instructor '{instructor_name}':")
        self._display_courses(filtered)
        return filtered

    def register_for_course(self, student, course_code):
        # Use facade pattern for enrollment
        course = get_course_by_code(course_code)
        if not course:
            print(f"[ERROR] Course {course_code} not found")
            return False
            
        return self.enrollment_facade.enroll_student(student, course)

    def drop_course(self, student, course_code):
        # Use facade pattern for course dropping
        course = get_course_by_code(course_code)
        if not course:
            print(f"[ERROR] Course {course_code} not found")
            return False
            
        return self.enrollment_facade.drop_student(student, course)

    def view_schedule(self, student):
        # Display student's current semester schedule
        print(f"[SCHEDULE] {student.name}'s Current Schedule:")
        
        if not student.current_semester_courses:
            print("  No courses enrolled for this semester")
            return
        
        for course_item in student.current_semester_courses:
            # Handle both string course codes and Course objects
            if isinstance(course_item, str):
                course = get_course_by_code(course_item)
                if not course:
                    print(f"  [ERROR] Course {course_item} not found")
                    continue
            else:
                course = course_item
            
            print(f"  {course.code} - {course.name}")
            
            # Handle instructor - could be string or object
            if hasattr(course.instructor, 'name'):
                instructor_name = course.instructor.name
            elif course.instructor:
                instructor_name = str(course.instructor)
            else:
                instructor_name = "TBA"
                
            print(f"    Instructor: {instructor_name}")
            print(f"    Credits: {course.credits}")
            print(f"    Location: {course.location}")
            if course.schedule:
                schedule_str = ", ".join([f"{day} {start}-{end}" for day, start, end in course.schedule])
                print(f"    Schedule: {schedule_str}")
            print()

    def track_progress(self, student):
        # Show academic progress summary
        print(f"[PROGRESS] {student.name}'s Academic Progress:")
        
        # Completed courses with grades
        if student.completed_courses:
            print("\n  Completed Courses:")
            total_credits = 0
            for course_code, grade in student.completed_courses.items():
                course = get_course_by_code(course_code)
                credits = course.credits if course else 3
                total_credits += credits
                print(f"    {course_code}: {grade} ({credits} credits)")
            print(f"  Total Credits Completed: {total_credits}")
        else:
            print("  No completed courses")
        
        # Current semester enrollment
        if student.current_semester_courses:
            print("\n  Current Semester Courses:")
            current_credits = 0
            for course_item in student.current_semester_courses:
                # Handle both string course codes and Course objects
                if isinstance(course_item, str):
                    course = get_course_by_code(course_item)
                    if not course:
                        print(f"    [ERROR] Course {course_item} not found")
                        continue
                else:
                    course = course_item
                
                current_credits += course.credits
                status = student.completed_courses.get(course.code, "In Progress")
                print(f"    {course.code} - {course.name}: {status} ({course.credits} credits)")
            print(f"  Current Semester Credits: {current_credits}")
        
        # Waitlisted courses
        if student.waitlisted_courses:
            print("\n  Waitlisted Courses:")
            for course_item in student.waitlisted_courses:
                # Handle both string course codes and Course objects
                if isinstance(course_item, str):
                    course = get_course_by_code(course_item)
                    if not course:
                        print(f"    [ERROR] Course {course_item} not found")
                        continue
                else:
                    course = course_item
                print(f"    {course.code} - {course.name}")

    def _display_courses(self, courses):
        # Helper to format course information display
        for course in courses:
            available_seats = course.capacity - len(course.enrolled_students)
            
            # Handle instructor - could be string or object
            if hasattr(course.instructor, 'name'):
                instructor_name = course.instructor.name
            elif course.instructor:
                instructor_name = str(course.instructor)
            else:
                instructor_name = "TBA"
            
            print(f"  {course.code} - {course.name}")
            print(f"    Description: {course.description}")
            print(f"    Instructor: {instructor_name}")
            print(f"    Seats: {available_seats}/{course.capacity} available")
            print(f"    Credits: {course.credits}")
            print(f"    Location: {course.location}")
            
            if course.schedule:
                schedule_str = ", ".join([f"{day} {start}-{end}" for day, start, end in course.schedule])
                print(f"    Schedule: {schedule_str}")
            
            if course.prerequisites:
                print(f"    Prerequisites: {', '.join(course.prerequisites)}")
            
            print()

    # Legacy methods for backwards compatibility
    def browse_courses(self, student, courses):
        # Legacy method wrapper
        return self.browse_all_courses(student)
    
    def list_students(self):
        # Display all students in system
        students = get_all_students()
        for student in students:
            print(f"[STUDENT] {student.id}: {student.name} ({student.email})")
        return students

    def view_student(self, student_id):
        # Get student by ID with error handling
        student = get_student_by_id(student_id)
        if student:
            print(f"[INFO] Student found: {student}")
            return student
        print(f"[ERROR] Student with ID {student_id} not found")
        return None
