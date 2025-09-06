import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

# PRESENTATION LAYER - Using Facade pattern for module access
from presentation.student_ui import student_menu
from presentation.faculty_ui import faculty_menu
from presentation.admin_ui import admin_menu

# start point with module selection facade
def main():
    while True:
        print("\n=== NEXUS ENROLL SYSTEM ===")
        print("1. Student Module")
        print("2. Faculty Module")
        print("3. Admin Module")
        print("4. Exit")

        choice = input("Select a module: ")

        if choice == "1":
            student_menu()
        elif choice == "2":
            faculty_menu()
        elif choice == "3":
            admin_menu()
        elif choice == "4":
            print("Exiting NexusEnroll. Goodbye!")
            break
        else:
            print("Invalid option. Try again.")

if __name__ == "__main__":
    main()
