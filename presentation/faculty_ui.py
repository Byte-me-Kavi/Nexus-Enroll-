# presentation/faculty_ui.py
from business.services.faculty_service import FacultyService
from business.patterns.singleton import NotificationSystem


def faculty_menu():
    # Main faculty authentication and menu entry point
    notification_system = NotificationSystem.get_instance()
    service = FacultyService()
    
    while True:
        print("\n=== NEXUS ENROLL - FACULTY MODULE ===")
        print("1. Login as Faculty")
        print("2. Back to Main Menu")
        
        choice = input("Select an option: ").strip()
        
        if choice == "1":
            faculty_id = input("Enter your faculty ID: ").strip()
            faculty = service.authenticate_faculty(faculty_id)
            
            if faculty:
                faculty_dashboard(faculty, service)
        elif choice == "2":
            notification_system.send_notification(
                None, "Returning to main menu", "INFO"
            )
            break
        else:
            notification_system.send_notification(
                None, "Invalid option. Please try again.", "INPUT_ERROR"
            )


def faculty_dashboard(faculty, service):
    # Main faculty dashboard with all available options
    notification_system = NotificationSystem.get_instance()  # Get singleton instance
    while True:
        print(f"\n=== FACULTY MENU - {faculty.name} ===")
        print("1. View My Courses")
        print("2. View Students in a Course")
        print("3. Assign Grades")
        print("4. View Class Roster")
        print("5. Request Course Change")
        print("6. View Pending Requests")
        print("7. Faculty Statistics")
        print("8. Logout")
        
        choice = input("Choose an option: ").strip()
        
        if choice == "1":
            view_my_courses(faculty, service)
        elif choice == "2":
            view_students_in_course(faculty, service)
        elif choice == "3":
            assign_grades_menu(faculty, service)
        elif choice == "4":
            view_class_roster_menu(faculty, service)
        elif choice == "5":
            request_course_change_menu(faculty, service)
        elif choice == "6":
            view_pending_requests(faculty, service)
        elif choice == "7":
            view_faculty_statistics(faculty, service)
        elif choice == "8":
            notification_system.send_notification(
                faculty, f"{faculty.name} logged out", "LOGOUT"
            )
            break
        else:
            notification_system.send_notification(
                faculty, "Invalid option. Please try again.", "INPUT_ERROR"
            )


def view_my_courses(faculty, service):
    # Show all courses taught by this faculty member
    print(f"\n=== MY COURSES - {faculty.name} ===")
    courses = service.view_my_courses(faculty)
    
    if courses:
        print("\nPress Enter to continue...")
        input()


def view_students_in_course(faculty, service):
    # Display students enrolled in selected course
    print(f"\n=== VIEW STUDENTS IN COURSE ===")
    
    # Show faculty's courses first
    courses = service.get_faculty_courses(faculty)
    if not courses:
        print("You are not teaching any courses this semester")
        return
    
    print("Your courses:")
    for i, course in enumerate(courses, 1):
        enrolled_count = len(course.enrolled_students) if course.enrolled_students else 0
        print(f"  {i}. {course.code} - {course.name} ({enrolled_count} students)")
    
    course_code = input("\nEnter course code to view students: ").strip().upper()
    service.view_course_roster(faculty, course_code)
    
    print("\nPress Enter to continue...")
    input()


def assign_grades_menu(faculty, service):
    # Grade assignment interface for faculty
    print(f"\n=== ASSIGN GRADES ===")
    
    # Show faculty's courses
    courses = service.get_faculty_courses(faculty)
    if not courses:
        print("You are not teaching any courses this semester")
        return
    
    print("Your courses:")
    for i, course in enumerate(courses, 1):
        enrolled_count = len(course.enrolled_students) if course.enrolled_students else 0
        print(f"  {i}. {course.code} - {course.name} ({enrolled_count} students)")
    
    course_code = input("\nEnter course code: ").strip().upper()
    
    # Show current grades first
    print(f"\n--- Current Grades for {course_code} ---")
    service.view_student_grades(faculty, course_code)
    
    while True:
        print(f"\n=== GRADE ASSIGNMENT - {course_code} ===")
        print("1. Assign Grade to Student")
        print("2. View All Grades")
        print("3. Back to Faculty Menu")
        
        choice = input("Choose an option: ").strip()
        
        if choice == "1":
            student_id = input("Enter student ID: ").strip()
            print("\nValid grades: A+, A, A-, B+, B, B-, C+, C, C-, D+, D, F")
            grade = input("Enter grade: ").strip()
            
            service.submit_grade(faculty, course_code, student_id, grade)
            
        elif choice == "2":
            service.view_student_grades(faculty, course_code)
            
        elif choice == "3":
            break
        else:
            print("[ERROR] Invalid option")
        
        print("\nPress Enter to continue...")
        input()


def view_class_roster_menu(faculty, service):
    # View detailed enrollment information for courses
    print(f"\n=== CLASS ROSTER ===")
    
    # Show faculty's courses
    courses = service.get_faculty_courses(faculty)
    if not courses:
        print("You are not teaching any courses this semester")
        return
    
    print("Your courses:")
    for i, course in enumerate(courses, 1):
        enrolled_count = len(course.enrolled_students) if course.enrolled_students else 0
        waitlist_count = len(course.waitlisted_students) if hasattr(course, 'waitlisted_students') and course.waitlisted_students else 0
        print(f"  {i}. {course.code} - {course.name}")
        print(f"      Enrolled: {enrolled_count}, Waitlisted: {waitlist_count}")
    
    course_code = input("\nEnter course code to view detailed roster: ").strip().upper()
    service.view_course_roster(faculty, course_code)
    
    print("\nPress Enter to continue...")
    input()


def request_course_change_menu(faculty, service):
    # Submit course modification requests to admin
    print(f"\n=== REQUEST COURSE CHANGE ===")
    
    # Show faculty's courses
    courses = service.get_faculty_courses(faculty)
    if not courses:
        print("You are not teaching any courses this semester")
        return
    
    print("Your courses:")
    for i, course in enumerate(courses, 1):
        print(f"  {i}. {course.code} - {course.name}")
    
    course_code = input("\nEnter course code to request changes for: ").strip().upper()
    
    print("\nAvailable change types:")
    print("1. Description")
    print("2. Prerequisites") 
    print("3. Capacity")
    print("4. Schedule")
    print("5. Location")
    
    change_choice = input("Select change type (1-5): ").strip()
    
    # Map choices to change types
    change_types = {
        "1": "description",
        "2": "prerequisites", 
        "3": "capacity",
        "4": "schedule",
        "5": "location"
    }
    
    if change_choice not in change_types:
        print("[ERROR] Invalid choice")
        return
    
    change_type = change_types[change_choice]
    
    # Handle different input types
    if change_type == "prerequisites":
        print("Enter prerequisites separated by commas (e.g., CS101, MATH201):")
        new_value = input("New prerequisites: ").strip()
    elif change_type == "capacity":
        new_value = input("New capacity (number): ").strip()
        try:
            int(new_value)  # Validate it's a number
        except ValueError:
            print("[ERROR] Capacity must be a number")
            return
    else:
        new_value = input(f"New {change_type}: ").strip()
    
    success = service.request_course_change(faculty, course_code, change_type, new_value)
    
    if success:
        print("\nYour request has been submitted and will be reviewed by the administration.")
    
    print("\nPress Enter to continue...")
    input()


def view_pending_requests(faculty, service):
    # Show all submitted course change requests
    print(f"\n=== PENDING REQUESTS - {faculty.name} ===")
    service.view_pending_requests(faculty)
    
    print("\nPress Enter to continue...")
    input()


def view_faculty_statistics(faculty, service):
    # Display teaching statistics and course metrics
    print(f"\n=== FACULTY STATISTICS ===")
    service.display_faculty_statistics(faculty)
    
    print("\nPress Enter to continue...")
    input()


if __name__ == "__main__":
    faculty_menu()
