from business.services.admin_service import AdminService
from business.patterns.singleton import NotificationSystem


# Main admin menu interface
def admin_menu():
    notification_system = NotificationSystem.get_instance()
    service = AdminService()
    
    while True:
        print("\n=== NEXUS ENROLL - ADMIN MODULE ===")
        print("1. Login as Admin")
        print("2. Back to Main Menu")
        
        choice = input("Select an option: ").strip()
        
        if choice == "1":
            admin_id = input("Enter your admin ID: ").strip()
            admin = service.authenticate_admin(admin_id)
            
            if admin:
                admin_dashboard(admin, service)
        elif choice == "2":
            notification_system.send_notification(
                None, "Returning to main menu", "INFO"
            )
            break
        else:
            notification_system.send_notification(
                None, "Invalid option. Please try again.", "INPUT_ERROR"
            )


# Admin dashboard with all menus
def admin_dashboard(admin, service):
    notification_system = NotificationSystem.get_instance()  # Get singleton instance
    while True:
        print(f"\n=== ADMIN MENU - {admin.name} ===")
        print("1. Course Management")
        print("2. Student Management") 
        print("3. Faculty Management")
        print("4. Force Enrollment/Drop")
        print("5. Review Change Requests")
        print("6. Generate Reports")
        print("7. System Statistics")
        print("8. Logout")
        
        choice = input("Choose an option: ").strip()
        
        if choice == "1":
            course_management_menu(admin, service)
        elif choice == "2":
            student_management_menu(admin, service)
        elif choice == "3":
            faculty_management_menu(admin, service)
        elif choice == "4":
            force_enrollment_menu(admin, service)
        elif choice == "5":
            review_change_requests_menu(admin, service)
        elif choice == "6":
            generate_reports_menu(admin, service)
        elif choice == "7":
            system_statistics_menu(admin, service)
        elif choice == "8":
            notification_system.send_notification(
                admin, f"{admin.name} logged out", "LOGOUT"
            )
            break
        else:
            notification_system.send_notification(
                admin, "Invalid option. Please try again.", "INPUT_ERROR"
            )

# Course management submenu
def course_management_menu(admin, service):
    while True:
        print(f"\n=== COURSE MANAGEMENT ===")
        print("1. Create New Course")
        print("2. Edit Course")
        print("3. Delete Course")
        print("4. View All Courses")
        print("5. Back to Admin Menu")
        
        choice = input("Choose an option: ").strip()
        
        if choice == "1":
            create_course_interface(admin, service)
        elif choice == "2":
            edit_course_interface(admin, service)
        elif choice == "3":
            delete_course_interface(admin, service)
        elif choice == "4":
            view_courses_interface(admin, service)
        elif choice == "5":
            break
        else:
            print("[ERROR] Invalid option")


# Interface create new course
def create_course_interface(admin, service):
    print(f"\n=== CREATE NEW COURSE ===")
    
    course_code = input("Course Code (e.g., CS101): ").strip().upper()
    if not course_code:
        print("[ERROR] Course code is required")
        return
    
    course_name = input("Course Name: ").strip()
    if not course_name:
        print("[ERROR] Course name is required")
        return
    
    # Get department
    department = input("Department (e.g., CS, MATH, ENG): ").strip().upper()
    if not department:
        department = "CS"  # Default department
    
    # Get instructor name - actual teacher name
    instructor_name = input(f"Enter instructor name for {department} department: ").strip()
    if not instructor_name:
        instructor_name = "TBA"
    
    print(f"[INFO] Course department: {department}")
    print(f"[INFO] Instructor assigned: {instructor_name}")

    try:
        capacity = int(input("Capacity: ").strip())
    except ValueError:
        print("[ERROR] Capacity must be a number")
        return
    
    location = input("Location (e.g., Room 101): ").strip()
    
    print("\nSchedule format: 'Monday 09:00-10:30, Wednesday 09:00-10:30'")
    schedule = input("Schedule: ").strip()
    
    try:
        credits = int(input("Credits: ").strip())
    except ValueError:
        print("[ERROR] Credits must be a number")
        return
    
    description = input("Description (optional): ").strip()
    
    prerequisites = input("Prerequisites (comma-separated, e.g., CS101, MATH201): ").strip()
    
    # Create the course
    success = service.create_course(
        course_code=course_code,
        course_name=course_name,
        instructor_name=instructor_name,
        capacity=capacity,
        location=location,
        schedule=schedule,
        credits=credits,
        department=department,  # Pass the department
        description=description,
        prerequisites=prerequisites if prerequisites else None
    )
    
    if success:
        print("\nCourse created successfully!")
    
    print("\nPress Enter to continue...")
    input()


# Interface for editing a course
def edit_course_interface(admin, service):
    print(f"\n=== EDIT COURSE ===")
    
    # Show all courses
    from data.course_data import get_all_courses
    courses = get_all_courses()
    
    print("Available Courses:")
    for course in courses:
        print(f"  {course.code} - {course.name}")
    
    course_code = input("\nEnter course code to edit: ").strip().upper()
    
    print("\nEditable fields:")
    print("1. name")
    print("2. description") 
    print("3. capacity")
    print("4. location")
    print("5. credits")
    print("6. prerequisites")
    
    field = input("Enter field to edit: ").strip().lower()
    new_value = input(f"Enter new value for {field}: ").strip()
    
    success = service.edit_course(course_code, field, new_value)
    
    if success:
        print(f"\nCourse {course_code} updated successfully!")
    
    print("\nPress Enter to continue...")
    input()


# Interface for deleting a course
def delete_course_interface(admin, service):
    print(f"\n=== DELETE COURSE ===")
    
    # Show all courses
    from data.course_data import get_all_courses
    courses = get_all_courses()
    
    print("Available Courses:")
    for course in courses:
        enrolled = len(course.enrolled_students) if course.enrolled_students else 0
        print(f"  {course.code} - {course.name} ({enrolled} students)")
    
    course_code = input("\nEnter course code to delete: ").strip().upper()
    
    # Confirmation
    confirm = input(f"Are you sure you want to delete {course_code}? (yes/no): ").strip().lower()
    if confirm == 'yes':
        success = service.delete_course(course_code)
        if success:
            print(f"\nCourse {course_code} deleted successfully!")
    else:
        print("Deletion cancelled")
    
    print("\nPress Enter to continue...")
    input()


# Interface for viewing all courses
def view_courses_interface(admin, service):
    print(f"\n=== ALL COURSES ===")
    
    from data.course_data import get_all_courses
    courses = get_all_courses()
    
    if not courses:
        print("No courses in the system")
        return
    
    for course in courses:
        enrolled_count = len(course.enrolled_students) if course.enrolled_students else 0
        waitlisted_count = len(course.waitlisted_students) if hasattr(course, 'waitlisted_students') and course.waitlisted_students else 0
        
        print(f"{course.code} - {course.name}")
        # Safely display instructor - handle both Faculty objects and strings
        if course.instructor:
            if hasattr(course.instructor, 'name'):
                instructor_display = course.instructor.name
            else:
                instructor_display = str(course.instructor)
        else:
            instructor_display = "TBA"
        print(f"  Instructor: {instructor_display}")
        print(f"  Enrollment: {enrolled_count}/{course.capacity}")
        if waitlisted_count > 0:
            print(f"  Waitlisted: {waitlisted_count}")
        print(f"  Location: {getattr(course, 'location', 'TBA')}")
        print(f"  Credits: {getattr(course, 'credits', 'TBA')}")
        print(f"  Prerequisites: {', '.join(getattr(course, 'prerequisites', [])) or 'None'}")
        print()
    
    print("\nPress Enter to continue...")
    input()


# Student management submenu
def student_management_menu(admin, service):
    while True:
        print(f"\n=== STUDENT MANAGEMENT ===")
        print("1. View All Students")
        print("2. View Student Details")
        print("3. Back to Admin Menu")
        
        choice = input("Choose an option: ").strip()
        
        if choice == "1":
            service.view_all_students()
            print("\nPress Enter to continue...")
            input()
        elif choice == "2":
            student_id = input("Enter student ID: ").strip()
            service.view_student_details(student_id)
            print("\nPress Enter to continue...")
            input()
        elif choice == "3":
            break
        else:
            print("[ERROR] Invalid option")


# Faculty management submenu
def faculty_management_menu(admin, service):
    while True:
        print(f"\n=== FACULTY MANAGEMENT ===")
        print("1. View All Faculty")
        print("2. View Faculty Details")
        print("3. Back to Admin Menu")
        
        choice = input("Choose an option: ").strip()
        
        if choice == "1":
            service.view_all_faculty()
            print("\nPress Enter to continue...")
            input()
        elif choice == "2":
            faculty_id = input("Enter faculty ID: ").strip()
            service.view_faculty_details(faculty_id)
            print("\nPress Enter to continue...")
            input()
        elif choice == "3":
            break
        else:
            print("[ERROR] Invalid option")


# Force enrollment/drop menu
def force_enrollment_menu(admin, service):
    while True:
        print(f"\n=== FORCE ENROLLMENT/DROP ===")
        print("1. Force Enroll Student")
        print("2. Force Drop Student")
        print("3. Back to Admin Menu")
        
        choice = input("Choose an option: ").strip()
        
        if choice == "1":
            student_id = input("Enter student ID: ").strip()
            course_code = input("Enter course code: ").strip().upper()
            
            success = service.force_enroll_student(student_id, course_code)
            if success:
                print("\nForce enrollment completed!")
            
            print("\nPress Enter to continue...")
            input()
            
        elif choice == "2":
            student_id = input("Enter student ID: ").strip()
            course_code = input("Enter course code: ").strip().upper()
            
            success = service.force_drop_student(student_id, course_code)
            if success:
                print("\nForce drop completed!")
            
            print("\nPress Enter to continue...")
            input()
            
        elif choice == "3":
            break
        else:
            print("[ERROR] Invalid option")


# Review course change requests
def review_change_requests_menu(admin, service):
    print(f"\n=== COURSE CHANGE REQUESTS ===")
    
    pending_requests = service.review_change_requests()
    
    if not pending_requests:
        print("\nPress Enter to continue...")
        input()
        return
    
    while True:
        print(f"\n=== REVIEW REQUESTS ===")
        print("1. Approve Request")
        print("2. Deny Request")
        print("3. Refresh List")
        print("4. Back to Admin Menu")
        
        choice = input("Choose an option: ").strip()
        
        if choice == "1":
            try:
                request_num = int(input("Enter request number to approve: ")) - 1
                if 0 <= request_num < len(pending_requests):
                    faculty, request = pending_requests[request_num]
                    success = service.approve_change_request(faculty, request)
                    if success:
                        print("\nRequest approved!")
                        # Remove from pending list
                        pending_requests.pop(request_num)
                else:
                    print("[ERROR] Invalid request number")
            except ValueError:
                print("[ERROR] Invalid input")
                
        elif choice == "2":
            try:
                request_num = int(input("Enter request number to deny: ")) - 1
                if 0 <= request_num < len(pending_requests):
                    faculty, request = pending_requests[request_num]
                    reason = input("Enter reason for denial (optional): ").strip()
                    service.deny_change_request(faculty, request, reason)
                    print("\nRequest denied!")
                    # Remove from pending list
                    pending_requests.pop(request_num)
                else:
                    print("[ERROR] Invalid request number")
            except ValueError:
                print("[ERROR] Invalid input")
                
        elif choice == "3":
            pending_requests = service.review_change_requests()
            
        elif choice == "4":
            break
        else:
            print("[ERROR] Invalid option")
        
        if choice in ["1", "2"]:
            print("\nPress Enter to continue...")
            input()


# Generate reports menu
def generate_reports_menu(admin, service):
    while True:
        print(f"\n=== GENERATE REPORTS ===")
        print("1. Enrollment Report")
        print("2. Back to Admin Menu")
        
        choice = input("Choose an option: ").strip()
        
        if choice == "1":
            service.generate_enrollment_report()
            print("\nPress Enter to continue...")
            input()
        elif choice == "2":
            break
        else:
            print("[ERROR] Invalid option")


# System statistics menu
def system_statistics_menu(admin, service):
    print(f"\n=== SYSTEM STATISTICS ===")
    service.generate_system_statistics()
    
    print("\nPress Enter to continue...")
    input()


if __name__ == "__main__":
    admin_menu()
