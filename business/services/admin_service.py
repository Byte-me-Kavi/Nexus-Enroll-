from data.admin_data import get_all_admins, get_admin_by_id
from data.student_data import get_all_students, get_student_by_id
from data.faculty_data import get_all_faculty, get_faculty_by_id
from data.course_data import get_all_courses, get_course_by_code
from business.patterns.singleton import NotificationSystem
from business.patterns.factory import Factory
from business.patterns.facade import EnrollmentFacade
from business.patterns.observer import ServiceNotifier
from business.models.admin import Admin
from business.models.course import Course
from business.models.student import Student
from business.models.faculty import Faculty


class AdminService:
    def __init__(self):
        # Initialize with singleton notification, facade enrollment, and factory patterns
        self.notification_system = NotificationSystem.get_instance()
        self.enrollment_facade = EnrollmentFacade()
        self.factory = Factory()
        
        # Observer Pattern: Register service as an observer (SOLID: Single Responsibility)
        self.service_observer = ServiceNotifier("AdminService")
        self.notification_system.add_observer(self.service_observer)

    def authenticate_admin(self, admin_id):
        # Validate admin credentials and return admin object
        try:
            admin_id = int(admin_id)
            admin = get_admin_by_id(admin_id)
            if admin:
                print(f"[INFO] Welcome {admin.name}!")
                return admin
            else:
                print(f"[ERROR] Admin with ID {admin_id} not found")
                return None
        except ValueError:
            print("[ERROR] Invalid admin ID format")
            return None

    # COURSE MANAGEMENT
    def create_course(self, course_code, course_name, instructor_name, capacity, location, schedule, credits, department="CS", description="", prerequisites=None):
        # Create new course with validation using factory pattern
        # Handle instructor assignment - can be Faculty object or string name
        instructor = instructor_name if instructor_name else "TBA"
        
        # Check if course already exists
        existing_course = get_course_by_code(course_code)
        if existing_course:
            print(f"[ERROR] Course {course_code} already exists")
            return False
        
        try:
            capacity = int(capacity)
            credits = int(credits)
        except ValueError:
            print("[ERROR] Capacity and credits must be numbers")
            return False
        
        # Parse prerequisites and validate they exist
        if prerequisites:
            prereq_list = [p.strip().upper() for p in prerequisites.split(',') if p.strip()]
            # Validate prerequisites exist
            for prereq in prereq_list:
                if not get_course_by_code(prereq):
                    print(f"[ERROR] Prerequisite course {prereq} does not exist")
                    return False
        else:
            prereq_list = []
        
        # Parse schedule format (e.g., "Monday 09:00-10:30")
        schedule_list = []
        if schedule:
            schedule_parts = schedule.split(',')
            for part in schedule_parts:
                part = part.strip()
                if part:
                    try:
                        # Expect format like "Monday 09:00-10:30"
                        day_time = part.split()
                        if len(day_time) == 2:
                            day = day_time[0]
                            time_range = day_time[1].split('-')
                            if len(time_range) == 2:
                                start_time = time_range[0]
                                end_time = time_range[1]
                                schedule_list.append((day, start_time, end_time))
                    except:
                        print(f"[WARNING] Invalid schedule format: {part}")
        
        # Create course using factory pattern
        course = self.factory.create_course(
            code=course_code,
            name=course_name,
            instructor=instructor,
            department=department,
            capacity=capacity,
            location=location,
            schedule=schedule_list,
            credits=credits,
            description=description,
            prerequisites=prereq_list
        )
        
        print(f"[SUCCESS] Course {course_code} - {course_name} created successfully")
        print(f"  Instructor Name: {instructor.name if hasattr(instructor, 'name') else instructor}")
        print(f"  Department: {department}")
        print(f"  Capacity: {capacity}")
        print(f"  Location: {location}")
        print(f"  Credits: {credits}")
        
        # Notify about new course creation
        self.notification_system.notify_all("COURSE_CREATED", f"New course created: {course_code} - {course_name}")
        
        return course

    def edit_course(self, course_code, field, new_value):
        # Edit specific course field with validation
        course = get_course_by_code(course_code)
        if not course:
            print(f"[ERROR] Course {course_code} not found")
            return False
        
        old_value = getattr(course, field, 'N/A')
        
        # Handle different field types
        if field == 'name':
            course.name = new_value
        elif field == 'description':
            course.description = new_value
        elif field == 'capacity':
            try:
                new_capacity = int(new_value)
                if new_capacity < len(course.enrolled_students):
                    print(f"[ERROR] Cannot reduce capacity below current enrollment ({len(course.enrolled_students)})")
                    return False
                course.capacity = new_capacity
            except ValueError:
                print("[ERROR] Capacity must be a number")
                return False
        elif field == 'location':
            course.location = new_value
        elif field == 'credits':
            try:
                course.credits = int(new_value)
            except ValueError:
                print("[ERROR] Credits must be a number")
                return False
        elif field == 'prerequisites':
            if new_value:
                prereq_list = [p.strip().upper() for p in new_value.split(',') if p.strip()]
                # Validate prerequisites exist
                for prereq in prereq_list:
                    if not get_course_by_code(prereq):
                        print(f"[ERROR] Prerequisite course {prereq} does not exist")
                        return False
                course.prerequisites = prereq_list
            else:
                course.prerequisites = []
        else:
            print(f"[ERROR] Field '{field}' cannot be edited")
            return False
        
        print(f"[SUCCESS] Course {course_code} updated")
        print(f"  {field}: {old_value} → {new_value}")
        
        # Notify about course update
        self.notification_system.notify_all("COURSE_UPDATED", f"Course {course_code} updated: {field} changed")
        
        return True

    def delete_course(self, course_code):
        # Delete course with enrollment safety checks
        course = get_course_by_code(course_code)
        if not course:
            print(f"[ERROR] Course {course_code} not found")
            return False
        
        # Check if students are enrolled
        if course.enrolled_students:
            print(f"[ERROR] Cannot delete course {course_code}: {len(course.enrolled_students)} students enrolled")
            print("Please move students to other courses first")
            return False
        
        # Remove from data store
        all_courses = get_all_courses()
        if course in all_courses:
            all_courses.remove(course)
        
        print(f"[SUCCESS] Course {course_code} - {course.name} deleted")
        
        # Notify about course deletion
        self.notification_system.notify_all("COURSE_DELETED", f"Course deleted: {course_code} - {course.name}")
        
        return True

    # STUDENT MANAGEMENT
    def view_all_students(self):
        # Display comprehensive student list with enrollment info
        students = get_all_students()
        if not students:
            print("[INFO] No students in the system")
            return
        
        print("[STUDENTS] All Students:")
        for student in students:
            enrolled_count = len(student.current_semester_courses) if hasattr(student, 'current_semester_courses') and student.current_semester_courses else 0
            completed_count = len(student.completed_courses) if student.completed_courses else 0
            
            print(f"  {student.id}. {student.name}")
            print(f"     Email: {student.email}")
            print(f"     Contact: {getattr(student, 'contact', 'N/A')}")
            print(f"     Enrolled: {enrolled_count} courses this semester")
            print(f"     Completed: {completed_count} courses")
            print()

    def view_student_details(self, student_id):
        # Show detailed student information including academic history
        try:
            student_id = int(student_id)
        except ValueError:
            print("[ERROR] Invalid student ID format")
            return None
        
        student = get_student_by_id(student_id)
        if not student:
            print(f"[ERROR] Student with ID {student_id} not found")
            return None
        
        print(f"[STUDENT DETAILS] {student.name} (ID: {student.id})")
        print(f"Email: {student.email}")
        print(f"Contact: {getattr(student, 'contact', 'N/A')}")
        
        # Current semester courses
        if hasattr(student, 'current_semester_courses') and student.current_semester_courses:
            print(f"\nCurrent Semester Courses ({len(student.current_semester_courses)}):")
            for course_code in student.current_semester_courses:
                course = get_course_by_code(course_code)
                if course:
                    print(f"  - {course_code}: {course.name}")
        else:
            print("\nCurrent Semester Courses: None")
        
        # Completed courses with grades
        if student.completed_courses:
            print(f"\nCompleted Courses ({len(student.completed_courses)}):")
            for course_code, grade in student.completed_courses.items():
                course = get_course_by_code(course_code)
                course_name = course.name if course else "Unknown Course"
                print(f"  - {course_code}: {course_name} (Grade: {grade})")
        else:
            print("\nCompleted Courses: None")
        
        # Waitlisted courses
        if hasattr(student, 'waitlisted_courses') and student.waitlisted_courses:
            print(f"\nWaitlisted Courses ({len(student.waitlisted_courses)}):")
            for course_code in student.waitlisted_courses:
                course = get_course_by_code(course_code)
                if course:
                    print(f"  - {course_code}: {course.name}")
        else:
            print("\nWaitlisted Courses: None")
        
        return student

    def force_enroll_student(self, student_id, course_code):
        # Admin override enrollment bypassing all requirements
        try:
            student_id = int(student_id)
        except ValueError:
            print("[ERROR] Invalid student ID format")
            return False
        
        student = get_student_by_id(student_id)
        course = get_course_by_code(course_code.upper())
        
        if not student:
            print(f"[ERROR] Student with ID {student_id} not found")
            return False
        
        if not course:
            print(f"[ERROR] Course {course_code} not found")
            return False
        
        # Check if already enrolled
        if student in course.enrolled_students:
            print(f"[ERROR] {student.name} is already enrolled in {course_code}")
            return False
        
        # Admin override - bypass all validation
        course.enrolled_students.append(student)
        
        # Update student's current courses
        if not hasattr(student, 'current_semester_courses'):
            student.current_semester_courses = []
        if course_code not in student.current_semester_courses:
            student.current_semester_courses.append(course_code)
        
        # Remove from waitlist if present
        if hasattr(course, 'waitlisted_students') and student in course.waitlisted_students:
            course.waitlisted_students.remove(student)
        
        if hasattr(student, 'waitlisted_courses') and course_code in student.waitlisted_courses:
            student.waitlisted_courses.remove(course_code)
        
        print(f"[ADMIN OVERRIDE] {student.name} force-enrolled in {course_code}")
        print(f"  Bypassed: Capacity ({len(course.enrolled_students)}/{course.capacity})")
        print(f"  Bypassed: Prerequisites check")
        print(f"  Bypassed: Schedule conflicts")
        
        # Notify about force enrollment
        self.notification_system.notify_all("FORCE_ENROLLMENT", f"Admin force-enrolled {student.name} in {course_code}")
        
        return True

    def force_drop_student(self, student_id, course_code):
        # Admin override to drop student from course
        try:
            student_id = int(student_id)
        except ValueError:
            print("[ERROR] Invalid student ID format")
            return False
        
        student = get_student_by_id(student_id)
        course = get_course_by_code(course_code.upper())
        
        if not student:
            print(f"[ERROR] Student with ID {student_id} not found")
            return False
        
        if not course:
            print(f"[ERROR] Course {course_code} not found")
            return False
        
        # Check if enrolled
        if student not in course.enrolled_students:
            print(f"[ERROR] {student.name} is not enrolled in {course_code}")
            return False
        
        # Force drop student
        course.enrolled_students.remove(student)
        
        # Update student's current courses
        if hasattr(student, 'current_semester_courses') and course_code in student.current_semester_courses:
            student.current_semester_courses.remove(course_code)
        
        print(f"[ADMIN OVERRIDE] {student.name} force-dropped from {course_code}")
        
        # Check waitlist and promote next student
        if hasattr(course, 'waitlisted_students') and course.waitlisted_students:
            next_student = course.waitlisted_students.pop(0)
            self.force_enroll_student(next_student.id, course_code)
            print(f"[WAITLIST] Promoted {next_student.name} from waitlist")
        
        # Notify about force drop
        self.notification_system.notify_all("FORCE_DROP", f"Admin force-dropped {student.name} from {course_code}")
        
        return True

    # FACULTY MANAGEMENT
    def view_all_faculty(self):
        # Display all faculty with teaching load information
        faculty_list = get_all_faculty()
        if not faculty_list:
            print("[INFO] No faculty in the system")
            return
        
        print("[FACULTY] All Faculty Members:")
        all_courses = get_all_courses()
        
        for faculty in faculty_list:
            # Count courses taught by this faculty - handle string instructors
            courses_taught = []
            for c in all_courses:
                if hasattr(c, 'instructor') and c.instructor:
                    # Handle both string and object instructors
                    if hasattr(c.instructor, 'id'):
                        if c.instructor.id == faculty.id:
                            courses_taught.append(c)
                    else:
                        # Instructor is a string - match by name
                        if str(c.instructor) == faculty.name:
                            courses_taught.append(c)
            
            print(f"  {faculty.id}. {faculty.name}")
            print(f"     Email: {faculty.email}")
            print(f"     Contact: {getattr(faculty, 'contact', 'N/A')}")
            print(f"     Courses Teaching: {len(courses_taught)}")
            
            # Show pending change requests
            pending_requests = len(faculty.pending_requests) if hasattr(faculty, 'pending_requests') and faculty.pending_requests else 0
            if pending_requests > 0:
                print(f"     Pending Change Requests: {pending_requests}")
            
            print()

    def view_faculty_details(self, faculty_id):
        # Show detailed faculty information and course assignments
        try:
            faculty_id = int(faculty_id)
        except ValueError:
            print("[ERROR] Invalid faculty ID format")
            return None
        
        faculty = get_faculty_by_id(faculty_id)
        if not faculty:
            print(f"[ERROR] Faculty with ID {faculty_id} not found")
            return None
        
        print(f"[FACULTY DETAILS] {faculty.name} (ID: {faculty.id})")
        print(f"Email: {faculty.email}")
        print(f"Contact: {getattr(faculty, 'contact', 'N/A')}")
        
        # Find courses taught by this faculty - handle string instructors
        all_courses = get_all_courses()
        courses_taught = []
        for c in all_courses:
            if hasattr(c, 'instructor') and c.instructor:
                # Handle both string and object instructors
                if hasattr(c.instructor, 'id'):
                    if c.instructor.id == faculty.id:
                        courses_taught.append(c)
                else:
                    # Instructor is a string - match by name
                    if str(c.instructor) == faculty.name:
                        courses_taught.append(c)
        
        if courses_taught:
            print(f"\nCourses Teaching ({len(courses_taught)}):")
            for course in courses_taught:
                enrolled_count = len(course.enrolled_students) if course.enrolled_students else 0
                print(f"  - {course.code}: {course.name} ({enrolled_count}/{course.capacity} students)")
        else:
            print("\nCourses Teaching: None")
        
        # Show pending change requests
        if hasattr(faculty, 'pending_requests') and faculty.pending_requests:
            print(f"\nPending Change Requests ({len(faculty.pending_requests)}):")
            for i, request in enumerate(faculty.pending_requests, 1):
                print(f"  {i}. Course: {request['course_code']}")
                print(f"     Type: {request['change_type']}")
                print(f"     Requested: {request['requested_value']}")
                print(f"     Status: {request['status']}")
                print()
        
        return faculty

    def review_change_requests(self):
        # Review all pending course change requests from faculty
        all_faculty = get_all_faculty()
        pending_requests = []
        
        for faculty in all_faculty:
            if hasattr(faculty, 'pending_requests') and faculty.pending_requests:
                for request in faculty.pending_requests:
                    if request['status'] == 'Pending':
                        pending_requests.append((faculty, request))
        
        if not pending_requests:
            print("[INFO] No pending course change requests")
            return
        
        print("[REQUESTS] Pending Course Change Requests:")
        for i, (faculty, request) in enumerate(pending_requests, 1):
            print(f"  {i}. From: {faculty.name}")
            print(f"     Course: {request['course_code']}")
            print(f"     Change Type: {request['change_type']}")
            print(f"     Current: {request['current_value']}")
            print(f"     Requested: {request['requested_value']}")
            print()
        
        return pending_requests

    def approve_change_request(self, faculty, request):
        # Approve faculty course change request
        course_code = request['course_code']
        change_type = request['change_type']
        new_value = request['requested_value']
        
        # Apply the change using edit_course method
        success = self.edit_course(course_code, change_type, new_value)
        
        if success:
            request['status'] = 'Approved'
            print(f"[APPROVED] Change request for {course_code} approved")
            
            # Notify faculty of approval
            self.notification_system.notify_all("REQUEST_APPROVED", 
                f"Your change request for {course_code} has been approved", faculty)
        else:
            print(f"[ERROR] Failed to apply change for {course_code}")
        
        return success

    def deny_change_request(self, faculty, request, reason=""):
        # Deny faculty course change request with optional reason
        request['status'] = 'Denied'
        request['denial_reason'] = reason
        
        print(f"[DENIED] Change request for {request['course_code']} denied")
        if reason:
            print(f"Reason: {reason}")
        
        # Notify faculty of denial
        message = f"Your change request for {request['course_code']} has been denied"
        if reason:
            message += f": {reason}"
        
        self.notification_system.notify_all("REQUEST_DENIED", message, faculty)

    # REPORTING
    def generate_enrollment_report(self):
        # Generate comprehensive system enrollment analytics
        all_courses = get_all_courses()
        all_students = get_all_students()
        
        print("[REPORT] Enrollment Report")
        print("=" * 50)
        
        total_capacity = sum(course.capacity for course in all_courses)
        total_enrolled = sum(len(course.enrolled_students) if course.enrolled_students else 0 for course in all_courses)
        total_waitlisted = sum(len(course.waitlisted_students) if hasattr(course, 'waitlisted_students') and course.waitlisted_students else 0 for course in all_courses)
        
        print(f"Overall Statistics:")
        print(f"  Total Courses: {len(all_courses)}")
        print(f"  Total Students: {len(all_students)}")
        print(f"  Total Capacity: {total_capacity}")
        print(f"  Total Enrolled: {total_enrolled}")
        print(f"  Total Waitlisted: {total_waitlisted}")
        print(f"  System Utilization: {(total_enrolled/total_capacity*100):.1f}%" if total_capacity > 0 else "  System Utilization: N/A")
        print()
        
        print("Course-by-Course Breakdown:")
        for course in sorted(all_courses, key=lambda c: c.code):
            enrolled_count = len(course.enrolled_students) if course.enrolled_students else 0
            waitlisted_count = len(course.waitlisted_students) if hasattr(course, 'waitlisted_students') and course.waitlisted_students else 0
            utilization = (enrolled_count / course.capacity * 100) if course.capacity > 0 else 0
            
            print(f"  {course.code} - {course.name}")
            
            # Handle instructor - could be string or object
            if hasattr(course, 'instructor') and course.instructor:
                if hasattr(course.instructor, 'name'):
                    instructor_name = course.instructor.name
                else:
                    instructor_name = str(course.instructor)
            else:
                instructor_name = 'TBA'
                
            print(f"    Instructor: {instructor_name}")
            print(f"    Enrollment: {enrolled_count}/{course.capacity} ({utilization:.1f}%)")
            if waitlisted_count > 0:
                print(f"    Waitlisted: {waitlisted_count}")
            print()

    def generate_system_statistics(self):
        # Generate comprehensive system performance statistics
        all_courses = get_all_courses()
        all_students = get_all_students()
        all_faculty = get_all_faculty()
        
        print("[REPORT] System Statistics")
        print("=" * 50)
        
        # Course statistics
        active_courses = len(all_courses)
        total_capacity = sum(course.capacity for course in all_courses)
        total_enrolled = sum(len(course.enrolled_students) if course.enrolled_students else 0 for course in all_courses)
        
        print(f"Course Statistics:")
        print(f"  Active Courses: {active_courses}")
        print(f"  Total Capacity: {total_capacity}")
        print(f"  Total Enrollments: {total_enrolled}")
        print(f"  Average Class Size: {(total_enrolled/active_courses):.1f}" if active_courses > 0 else "  Average Class Size: N/A")
        print()
        
        # Student statistics
        active_students = len(all_students)
        students_with_courses = sum(1 for s in all_students if hasattr(s, 'current_semester_courses') and s.current_semester_courses)
        
        print(f"Student Statistics:")
        print(f"  Total Students: {active_students}")
        print(f"  Students with Enrollments: {students_with_courses}")
        print(f"  Average Courses per Student: {(total_enrolled/active_students):.1f}" if active_students > 0 else "  Average Courses per Student: N/A")
        print()
        
        # Faculty statistics
        active_faculty = len(all_faculty)
        
        # Count faculty with courses - handle string instructors
        faculty_with_courses = 0
        for f in all_faculty:
            has_courses = False
            for c in all_courses:
                if hasattr(c, 'instructor') and c.instructor:
                    # Handle both string and object instructors
                    if hasattr(c.instructor, 'id'):
                        # Instructor is an object with id
                        if c.instructor.id == f.id:
                            has_courses = True
                            break
                    else:
                        # Instructor is a string - match by name
                        instructor_str = str(c.instructor)
                        if instructor_str == f.name:
                            has_courses = True
                            break
            if has_courses:
                faculty_with_courses += 1
        
        print(f"Faculty Statistics:")
        print(f"  Total Faculty: {active_faculty}")
        print(f"  Faculty Teaching: {faculty_with_courses}")
        print(f"  Average Courses per Faculty: {(active_courses/faculty_with_courses):.1f}" if faculty_with_courses > 0 else "  Average Courses per Faculty: N/A")
        print()
        
        # Notification and system activity statistics
        notifications = self.notification_system.get_notifications()
        print(f"System Activity:")
        print(f"  Total Notifications: {len(notifications)}")
        
        # Count notifications by type
        notification_types = {}
        for notif in notifications:
            notif_type = notif['type']
            notification_types[notif_type] = notification_types.get(notif_type, 0) + 1
        
        for notif_type, count in sorted(notification_types.items()):
            print(f"  {notif_type}: {count}")
