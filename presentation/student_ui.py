# PRESENTATION LAYER: Student interface using Singleton notification system
from business.services.student_service import StudentService
from business.patterns.singleton import NotificationSystem
from business.patterns.observer import StudentNotifier
from data.student_data import get_student_by_id

class StudentUI:
    # UI Layer: Student interface with Singleton notification integration
    def __init__(self):
        # Using Singleton pattern for global notification system
        self.notification_system = NotificationSystem()
        self.student_service = StudentService()
        
    def show_menu(self, student):
        # Observer Pattern: Register student-specific observer (KISS: Simple and focused)
        student_observer = StudentNotifier(student)
        self.notification_system.add_observer(student_observer)
        
        try:
            # Main student menu with course operations
            while True:
                print(f"\n=== STUDENT MENU - {student.name} ===")
                print("1. View All Courses")
                print("2. Search Courses")
                print("3. Register for a Course")
                print("4. Drop a Course") 
                print("5. View Schedule")
                print("6. Track Progress")
                print("7. Logout")
                
                try:
                    choice = input("Choose an option: ").strip()
                    
                    if choice == "1":
                        self.student_service.browse_all_courses(student)
                        
                    elif choice == "2":
                        self.search_courses_menu(student)
                        
                    elif choice == "3":
                        self.register_for_course(student)
                        
                    elif choice == "4":
                        self.drop_course(student)
                        
                    elif choice == "5":
                        self.student_service.view_schedule(student)
                        
                    elif choice == "6":
                        self.student_service.track_progress(student)
                        
                    elif choice == "7":
                        self.notification_system.send_notification(
                            student, f"{student.name} logged out", "LOGOUT"
                        )
                        break
                        
                    else:
                        self.notification_system.send_notification(
                            student, "Invalid option. Please try again.", "INPUT_ERROR"
                        )
                        
                except KeyboardInterrupt:
                    self.notification_system.send_notification(
                        student, f"{student.name} logged out", "LOGOUT"
                    )
                    break
                except Exception as e:
                    self.notification_system.send_notification(
                        student, f"An error occurred: {e}", "SYSTEM_ERROR"
                    )
        finally:
            # Observer Pattern: Clean up observer when done (SOLID: Proper resource management)
            self.notification_system.remove_observer(student_observer)
    
    def search_courses_menu(self, student):
        # Course search options submenu
        print("\n=== SEARCH COURSES ===")
        print("1. Search by Department")
        print("2. Search by Course Code")
        print("3. Search by Keyword")
        print("4. Search by Instructor")
        print("5. Back to Main Menu")
        
        choice = input("Choose search option: ").strip()
        
        if choice == "1":
            department = input("Enter department (e.g., CS, MATH): ").strip()
            self.student_service.search_courses_by_department(student, department)
            
        elif choice == "2":
            course_code = input("Enter course code (e.g., CS101): ").strip()
            self.student_service.search_courses_by_code(student, course_code)
            
        elif choice == "3":
            keyword = input("Enter keyword to search in course name/description: ").strip()
            self.student_service.search_courses_by_keyword(student, keyword)
            
        elif choice == "4":
            instructor = input("Enter instructor name: ").strip()
            self.student_service.search_courses_by_instructor(student, instructor)
            
        elif choice == "5":
            return
            
        else:
            self.notification_system.send_notification(
                student, "Invalid search option", "INPUT_ERROR"
            )
    
    def register_for_course(self, student):
        # Handle student course registration
        course_code = input("Enter course code to register: ").strip().upper()
        if course_code:
            success = self.student_service.register_for_course(student, course_code)
            if success:
                self.notification_system.send_notification(
                    student, f"Registration completed for {course_code}", "SUCCESS"
                )
            else:
                self.notification_system.send_notification(
                    student, f"Registration failed for {course_code}", "ERROR"
                )
        else:
            self.notification_system.send_notification(
                student, "Please enter a valid course code", "INPUT_ERROR"
            )
    
    def drop_course(self, student):
        # Handle student course dropping
        # Show current courses first
        if not student.current_semester_courses:
            self.notification_system.send_notification(
                student, "You are not enrolled in any courses this semester", "INFO"
            )
            return
            
        print("\nYour current courses:")
        for i, course in enumerate(student.current_semester_courses, 1):
            print(f"{i}. {course.code} - {course.name}")
        
        course_code = input("Enter course code to drop: ").strip().upper()
        if course_code:
            success = self.student_service.drop_course(student, course_code)
            if success:
                self.notification_system.send_notification(
                    student, f"Dropped course {course_code}", "SUCCESS"
                )
            else:
                self.notification_system.send_notification(
                    student, f"Failed to drop course {course_code}", "ERROR"
                )
        else:
            self.notification_system.send_notification(
                student, "Please enter a valid course code", "INPUT_ERROR"
            )


def student_menu():
    # Main entry point for student module
    ui = StudentUI()
    notification_system = NotificationSystem()  # Get singleton instance
    
    try:
        student_id = int(input("Enter your student ID: "))
        student = get_student_by_id(student_id)
        
        if not student:
            notification_system.send_notification(
                None, f"Student with ID {student_id} not found", "ERROR"
            )
            # Register new student
            student_name = input("Enter your name: ").strip()
            student_email = input("Enter your email: ").strip()
            student_contact = input("Enter your contact number: ").strip()
            student = StudentService().register_new_student(student_id, student_name, student_email, student_contact)
            return

        notification_system.send_notification(
            student, f"Welcome {student.name}!", "LOGIN_SUCCESS"
        )
        ui.show_menu(student)
        
    except ValueError:
        notification_system.send_notification(
            None, "Please enter a valid student ID (number)", "INPUT_ERROR"
        )
    except KeyboardInterrupt:
        notification_system.send_notification(
            None, "Goodbye!", "LOGOUT"
        )
    except Exception as e:
        notification_system.send_notification(
            None, f"An error occurred: {e}", "SYSTEM_ERROR"
        )


if __name__ == "__main__":
    student_menu()
