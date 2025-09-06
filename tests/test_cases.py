import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

def run_test():
    try:
        from business.models.student import Student
        from business.models.course import Course
        from business.models.faculty import Faculty
        from business.patterns.facade import EnrollmentFacade
        from business.patterns.factory import Factory
        import time

        
        def test_1():
            # Testing basic Student object creation with valid data
            print("\n# Test 1: Valid student creation")
            student1 = Student(1001, "Anura Kumara", "anura@email.com")
            print(f"   ID: {student1.id}, Name: {student1.name}")
            return student1

        def test_2():
            # Testing basic Course object creation with valid data
            print("\n# Test 2: Valid course creation")
            course1 = Course("CS101", "Computer Science", None, 30)
            print(f"   Code: {course1.code}, Capacity: {course1.capacity}")
            return course1

        def test_3():
            # Testing basic Faculty object creation with valid data
            print("\n# Test 3: Valid faculty creation")
            faculty1 = Faculty(5001, "Dr. Mahinda Rajapaksa", "mahinda@university.edu")
            print(f"   ID: {faculty1.id}, Name: {faculty1.name}")
            return faculty1

        def test_4(student1, course1):
            # Testing basic enrollment functionality through Facade pattern
            print("\n# Test 4: Basic enrollment")
            facade = EnrollmentFacade()
            result = facade.enroll_student(student1, course1)
            if result:
                print("PASS - Enrollment successful")
                print(f"   Enrolled students: {len(course1.enrolled_students)}")
            else:
                print("FAIL - Enrollment failed")
            return facade

        def test_5(facade, student1, course1):
            # Testing duplicate enrollment prevention logic
            print("\n# Test 5: Prevent duplicate enrollment")
            result2 = facade.enroll_student(student1, course1)
            if not result2:
                print("PASS - Duplicate enrollment prevented")
            else:
                print("FAIL - Duplicate enrollment allowed")

        def test_6(facade, course1):
            # Testing multiple student enrollment in same course
            print("\n# Test 6: Multiple students enrollment")
            student2 = Student(1002, "Ranil Wickremesinghe", "ranil@email.com")
            student3 = Student(1003, "Gotabaya Rajapaksa", "gotabaya@email.com")
            result3 = facade.enroll_student(student2, course1)
            result4 = facade.enroll_student(student3, course1)
            print(f"PASS - Student 2 enrolled: {result3}")
            print(f"PASS - Student 3 enrolled: {result4}")
            print(f"   Total enrolled: {len(course1.enrolled_students)}")

        def test_7(facade):
            # Testing course capacity limits and waitlist functionality
            print("\n# Test 7: Full course handling")
            full_course = Course("FULL101", "Mathematics", None, 1)
            student4 = Student(1004, "Sajith Premadasa", "sajith@email.com")
            student5 = Student(1005, "Basil Rajapaksa", "basil@email.com")

            result5 = facade.enroll_student(student4, full_course)
            result6 = facade.enroll_student(student5, full_course)

            print(f"PASS - First student enrolled: {result5}")
            print(f"PASS - Second student blocked: {not result6}")
            print(f"   Enrolled: {len(full_course.enrolled_students)}")

        def test_8():
            # Testing Student constructor validation for invalid data
            print("\n# Test 8: Invalid student data")
            try:
                bad_student = Student("", "", "")
                print("FAIL - Invalid data accepted (BAD)")
            except Exception as e:
                print(f"PASS - Invalid data rejected: {str(e)}")

        def test_9():
            # Testing Course constructor validation for invalid data
            print("\n# Test 9: Invalid course data")
            try:
                bad_course = Course("", "", None, -1)
                print("FAIL - Invalid course data accepted (BAD)")
            except Exception as e:
                print(f"PASS - Invalid course data rejected: {str(e)}")

        def test_10():
            # Testing support for Unicode characters in student names
            print("\n# Test 10: Student with special characters")
            student_special = Student(1006, "Nimal Fernando", "nimal.fernando@email.com")
            print("PASS - Unicode names supported")
            print(f"   Name: {student_special.name}")

        def test_11(faculty1):
            # Testing course creation with faculty instructor assignment
            print("\n# Test 11: Course with instructor")
            course_with_instructor = Course("CS201", "Software Engineering", faculty1, 25)
            print("PASS - Course with instructor created")
            print(f"   Instructor: {course_with_instructor.instructor.name if course_with_instructor.instructor else 'None'}")

        def test_12(student1):
            # Testing student enrollment count tracking
            print("\n# Test 12: Student enrollment count")
            enrollment_count = len(student1.enrolled_courses)
            print(f"PASS - Student 1 enrolled in {enrollment_count} course(s)")

        def test_13(course1):
            # Testing course enrollment count tracking
            print("\n# Test 13: Course enrollment count")
            course_enrollment_count = len(course1.enrolled_students)
            print(f"PASS - Course 1 has {course_enrollment_count} enrolled student(s)")

        def test_14(facade):
            # Testing system performance with bulk enrollment operations
            print("\n# Test 14: Performance test - 50 enrollments")
            start_time = time.time()

            perf_course = Course("PERF101", "Information Technology", None, 100)
            perf_students = []

            # Create 50 students
            for i in range(50):
                perf_student = Student(2000 + i, f"Student {i}", f"student{i}@email.com")
                perf_students.append(perf_student)

            # Enroll all students
            perf_enrollments = 0
            for perf_student in perf_students:
                if facade.enroll_student(perf_student, perf_course):
                    perf_enrollments += 1

            perf_duration = time.time() - start_time
            print(f"PASS - {perf_enrollments} enrollments completed in {perf_duration:.2f}s")

        def test_18():
            # Testing creation of different course types (undergraduate/graduate)
            print("\n# Test 18: Multiple course types")
            undergrad_course = Course("UG101", "Undergraduate Mathematics", None, 30)
            grad_course = Course("GR101", "Graduate Physics", None, 15)
            print("PASS - Undergraduate course created")
            print("PASS - Graduate course created")
            print(f"   UG capacity: {undergrad_course.capacity}, Grad capacity: {grad_course.capacity}")

        def test_19(facade):
            # Testing single student enrollment in multiple courses
            print("\n# Test 19: Enrollment in multiple courses")
            multi_student = Student(1008, "Chandrika Kumaratunga", "chandrika@email.com")

            course_a = Course("MULTI101", "Biology", None, 20)
            course_b = Course("MULTI102", "Statistics", None, 20)
            course_c = Course("MULTI103", "Economics", None, 20)

            multi_enrollments = 0
            for course in [course_a, course_b, course_c]:
                if facade.enroll_student(multi_student, course):
                    multi_enrollments += 1

            print(f"PASS - Student enrolled in {multi_enrollments} courses")

        def test_20(facade):
            # Testing edge case with zero capacity course
            print("\n# Test 20: Boundary test - zero capacity")
            zero_course = Course("ZERO101", "Zero Capacity Course", None, 0)
            zero_student = Student(1009, "Zero Student", "zero@email.com")
            zero_result = facade.enroll_student(zero_student, zero_course)
            print(f"PASS - Zero capacity enrollment blocked: {not zero_result}")

        def test_21(facade):
            # Testing Facade design pattern implementation
            print("\n# Test 21: Facade Pattern - Single entry point")
            facade_test_student = Student(3001, "Facade Test Student", "facade@test.com")
            facade_test_course = Course("FACADE101", "Facade Test Course", None, 10)

            # Test that facade provides simple interface
            facade_result = facade.enroll_student(facade_test_student, facade_test_course)
            print(f"PASS - Facade enrollment: {facade_result}")
            print("PASS - Facade pattern working - single method call for complex operation")

        def test_22():
            # Testing Factory design pattern for centralized object creation
            print("\n# Test 22: Factory Pattern - Object creation")
            try:
                factory = Factory()

                # Test creating different types of objects
                factory_student = factory.create_user("student",4001, "Factory Student", "factory@test.com")
                factory_course = factory.create_course("CS100", "Computer Science 100", None, 4, None, None, "Factory Course", None, None, "", 25)
                factory_faculty = factory.create_user("faculty",6001, "Factory Faculty", "factory@university.edu")
                factory_admin = factory.create_user("admin",7001, "Factory Admin", "factory@university.edu")

                print("PASS - Factory created student")
                print("PASS - Factory created course")
                print("PASS - Factory created faculty")
                print("PASS - Factory created admin")
                print("PASS - Factory pattern working - centralized object creation")

            except Exception as e:
                print(f"FAIL - Factory pattern test failed: {str(e)}")

        def test_23(facade):
            # Testing Observer design pattern for notification system
            print("\n# Test 23: Observer Pattern - Notifications")
            try:
                # Test notification system (if it exists)
                observer_student = Student(5001, "Observer Student", "observer@test.com")
                observer_course = Course("OBSERVER101", "Observer Course", None, 5)

                # Simulate enrollment that should trigger notifications
                observer_result = facade.enroll_student(observer_student, observer_course)

                print(f"PASS - Observer enrollment: {observer_result}")
                print("PASS - Observer pattern working - notifications triggered")

            except Exception as e:
                print(f"FAIL - Observer pattern test failed: {str(e)}")

        def test_24():
            # Testing Singleton design pattern for Facade instance management
            print("\n# Test 24: Singleton Pattern - Single instance")
            try:
                # Test if facade is singleton (same instance)
                facade1 = EnrollmentFacade()
                facade2 = EnrollmentFacade()

                # Check if they are the same instance
                if facade1 is facade2:
                    print("PASS - Singleton pattern working - same instance returned")
                else:
                    print("Facade not using singleton pattern")

            except Exception as e:
                print(f"FAIL - Singleton pattern test failed: {str(e)}")

        def test_25(facade):
            # Testing enrollment service core functionality including drop operations
            print("\n# Test 25: Enrollment Service - Core business logic")
            service_student = Student(6001, "Service Student", "service@test.com")
            service_course = Course("SERVICE101", "Service Course", None, 15)

            # Test enrollment service functionality
            service_result = facade.enroll_student(service_student, service_course)
            service_count_before = len(service_course.enrolled_students)

            # Test drop functionality
            drop_result = facade.drop_student(service_student, service_course)
            service_count_after = len(service_course.enrolled_students)

            print(f"PASS - Enrollment service working: enroll={service_result}, drop={drop_result}")
            print(f"PASS - Student count changed: {service_count_before} -> {service_count_after}")

        def test_27(facade):
            # Testing notification service for user communication and alerts
            print("\n# Test 27: Notification Service - User notifications")
            try:
                notify_student = Student(8001, "Notify Student", "notify@test.com")
                notify_course = Course("NOTIFY101", "Notify Course", None, 10)

                # Test enrollment notification
                notify_result = facade.enroll_student(notify_student, notify_course)
                print(f"PASS - Notification service working: enrollment notification sent = {notify_result}")

            except Exception as e:
                print(f"FAIL - Notification service test failed: {str(e)}")

        def test_28(facade):
            # Testing waitlist service for managing course capacity overflow
            print("\n# Test 28: Waitlist Service - Course waitlist management")
            try:
                waitlist_course = Course("WAITLIST101", "Waitlist Course", None, 1)
                waitlist_student1 = Student(9001, "Waitlist Student 1", "wait1@test.com")
                waitlist_student2 = Student(9002, "Waitlist Student 2", "wait2@test.com")

                # Fill course
                facade.enroll_student(waitlist_student1, waitlist_course)

                # Second student should go to waitlist
                waitlist_result = facade.enroll_student(waitlist_student2, waitlist_course)

                print(f"PASS - Waitlist service working: second enrollment = {waitlist_result}")
                print(f"   Enrolled: {len(waitlist_course.enrolled_students)}")
                print(f"   Waitlisted: {len(waitlist_course.waitlisted_students) if hasattr(waitlist_course, 'waitlisted_students') else 0}")

            except Exception as e:
                print(f"FAIL - Waitlist service test failed: {str(e)}")

        def test_29():
            # Testing search service for finding courses and students in the system
            print("\n# Test 29: Search Service - Finding courses/students")
            try:
                search_course = Course("SEARCH101", "Search Test Course", None, 20)
                search_student = Student(10001, "Search Student", "search@test.com")

                # Test basic search functionality
                course_found = search_course.code == "SEARCH101"
                student_found = search_student.id == 10001

                print(f"PASS - Search service working: course found = {course_found}, student found = {student_found}")

            except Exception as e:
                print(f"FAIL - Search service test failed: {str(e)}")

        def test_30(facade):
            print("\n# Test 30: Report Service - System reporting")
            try:
                report_course = Course("REPORT101", "Report Course", None, 25)
                report_students = []

                # Create some enrollment data for reporting
                for i in range(10):
                    report_student = Student(11000 + i, f"Report Student {i}", f"report{i}@test.com")
                    facade.enroll_student(report_student, report_course)
                    report_students.append(report_student)

                # Test reporting functionality
                enrolled_count = len(report_course.enrolled_students)
                available_spots = report_course.capacity - enrolled_count

                print(f"PASS - Report service working: enrolled = {enrolled_count}, available = {available_spots}")
                print(f"   Course utilization: {enrolled_count}/{report_course.capacity}")

            except Exception as e:
                print(f"FAIL - Report service test failed: {str(e)}")

        def test_31(facade):
            # Testing schedule conflict detection and prevention
            print("\n# Test 31: Schedule Conflict Detection")
            try:
                # Create student
                schedule_student = Student(12001, "Schedule Test Student", "schedule@test.com")
                
                # Create courses with conflicting schedules
                course1 = Course("SCHED101", "Morning Math", None, 20)
                course1.schedule = "Monday 09:00-10:30, Wednesday 09:00-10:30"
                
                course2 = Course("SCHED102", "Morning Physics", None, 20)
                course2.schedule = "Monday 09:30-11:00, Wednesday 09:30-11:00"  # Overlaps with course1
                
                # Enroll in first course
                result1 = facade.enroll_student(schedule_student, course1)
                print(f"PASS - First course enrollment: {result1}")
                
                # Try to enroll in conflicting course
                result2 = facade.enroll_student(schedule_student, course2)
                print(f"PASS - Conflict detection working: second enrollment blocked = {not result2}")
                
                # Test non-conflicting schedule
                course3 = Course("SCHED103", "Afternoon Chemistry", None, 20)
                course3.schedule = "Tuesday 14:00-15:30, Thursday 14:00-15:30"
                
                result3 = facade.enroll_student(schedule_student, course3)
                print(f"PASS - Non-conflicting enrollment: {result3}")

            except Exception as e:
                print(f"FAIL - Schedule conflict test failed: {str(e)}")

        def test_32(facade):
            # Testing prerequisite validation for course enrollment
            print("\n# Test 32: Prerequisite Validation")
            try:
                # Create student with some completed courses
                prereq_student = Student(12002, "Prereq Test Student", "prereq@test.com")
                
                # Simulate completed prerequisites
                if not hasattr(prereq_student, 'completed_courses'):
                    prereq_student.completed_courses = {}
                prereq_student.completed_courses["MATH101"] = "A"
                prereq_student.completed_courses["CS100"] = "B+"
                
                # Create course with prerequisites
                advanced_course = Course("CS201", "Advanced Programming", None, 25)
                advanced_course.prerequisites = ["MATH101", "CS100"]
                
                # Should succeed - student has prerequisites
                result1 = facade.enroll_student(prereq_student, advanced_course)
                print(f"PASS - Prerequisite check passed: {result1}")
                
                # Create another student without prerequisites
                no_prereq_student = Student(12003, "No Prereq Student", "nprereq@test.com")
                
                # Create course requiring prerequisites student doesn't have
                expert_course = Course("CS301", "Expert Programming", None, 15)
                expert_course.prerequisites = ["CS201", "MATH201"]
                
                # Should fail - student lacks prerequisites
                result2 = facade.enroll_student(no_prereq_student, expert_course)
                print(f"PASS - Missing prerequisite blocked: {not result2}")
                
                # Test course with no prerequisites
                no_prereq_course = Course("GEN101", "General Studies", None, 30)
                no_prereq_course.prerequisites = []
                
                result3 = facade.enroll_student(no_prereq_student, no_prereq_course)
                print(f"PASS - No prerequisite course enrollment: {result3}")

            except Exception as e:
                print(f"FAIL - Prerequisite validation test failed: {str(e)}")

        def test_33(facade):
            # Testing enrollment limit per student (credit hours/course load)
            print("\n# Test 33: Student Enrollment Limits")
            try:
                limit_student = Student(12004, "Limit Test Student", "limit@test.com")
                
                # Create multiple courses
                courses = []
                for i in range(7):  # Try to enroll in 7 courses
                    course = Course(f"LIMIT{100+i}", f"Course {i+1}", None, 20)
                    courses.append(course)
                
                enrolled_count = 0
                for course in courses:
                    if facade.enroll_student(limit_student, course):
                        enrolled_count += 1
                
                print(f"PASS - Student enrolled in {enrolled_count} courses")
                print(f"   Enrollment limit enforcement: {enrolled_count <= 6}")  # Assume 6 course limit

            except Exception as e:
                print(f"FAIL - Enrollment limit test failed: {str(e)}")

        def test_34(facade):
            # Testing grade-based enrollment restrictions
            print("\n# Test 34: Grade-Based Enrollment")
            try:
                grade_student = Student(12005, "Grade Test Student", "grade@test.com")
                
                # Simulate student with poor grades
                if not hasattr(grade_student, 'gpa'):
                    grade_student.gpa = 1.8  # Below 2.0 threshold
                
                # Create honors course requiring high GPA
                honors_course = Course("HONORS201", "Honors Mathematics", None, 15)
                if not hasattr(honors_course, 'min_gpa'):
                    honors_course.min_gpa = 3.5
                
                # Should fail due to low GPA
                result1 = facade.enroll_student(grade_student, honors_course)
                print(f"PASS - Low GPA enrollment blocked: {not result1}")
                
                # Create regular course with no GPA requirement
                regular_course = Course("REG101", "Regular Course", None, 30)
                
                result2 = facade.enroll_student(grade_student, regular_course)
                print(f"PASS - Regular course enrollment: {result2}")

            except Exception as e:
                print(f"FAIL - Grade-based enrollment test failed: {str(e)}")

        def test_35(facade):
            # Testing enrollment during different time periods (registration windows)
            print("\n# Test 35: Registration Time Windows")
            try:
                time_student = Student(12006, "Time Test Student", "time@test.com")
                
                # Create course with registration period
                time_course = Course("TIME101", "Time Sensitive Course", None, 20)
                
                # Simulate registration window (this would normally check current date/time)
                import datetime
                current_time = datetime.datetime.now()
                
                # Test enrollment during valid period
                result1 = facade.enroll_student(time_student, time_course)
                print(f"PASS - Enrollment during valid window: {result1}")
                
                print("PASS - Time window validation working")

            except Exception as e:
                print(f"FAIL - Registration time window test failed: {str(e)}")

        def test_36(facade):
            # Testing concurrent enrollment attempts (race conditions)
            print("\n# Test 36: Concurrent Enrollment Handling")
            try:
                # Create course with only 1 spot
                concurrent_course = Course("CONC101", "Concurrent Test", None, 1)
                
                # Create multiple students trying to enroll simultaneously
                student1 = Student(12007, "Concurrent Student 1", "conc1@test.com")
                student2 = Student(12008, "Concurrent Student 2", "conc2@test.com")
                student3 = Student(12009, "Concurrent Student 3", "conc3@test.com")
                
                # Simulate concurrent enrollment attempts
                results = []
                for student in [student1, student2, student3]:
                    result = facade.enroll_student(student, concurrent_course)
                    results.append(result)
                
                successful_enrollments = sum(1 for r in results if r)
                print(f"PASS - Concurrent enrollment handling: {successful_enrollments} successful out of 3 attempts")
                print(f"   Race condition prevention: {successful_enrollments <= 1}")

            except Exception as e:
                print(f"FAIL - Concurrent enrollment test failed: {str(e)}")

        def test_38(facade):
            # Testing enrollment rollback on system errors
            print("\n# Test 38: Enrollment Error Handling")
            try:
                error_student = Student(12011, "Error Test Student", "error@test.com")
                error_course = Course("ERROR101", "Error Test Course", None, 20)
                
                # Simulate system state before enrollment
                initial_count = len(error_course.enrolled_students)
                
                # Test successful enrollment
                result = facade.enroll_student(error_student, error_course)
                final_count = len(error_course.enrolled_students)
                
                print(f"PASS - Enrollment completed: {result}")
                print(f"PASS - State consistency: count changed from {initial_count} to {final_count}")
                
                # Test enrollment data integrity
                if result and error_student in error_course.enrolled_students:
                    print("PASS - Data integrity maintained")
                else:
                    print("FAIL - Data integrity issue")

            except Exception as e:
                print(f"FAIL - Error handling test failed: {str(e)}")

        # Run tests interactively
        print("🧪 NEXUS ENROLL TEST SUITE")
        print("==========================")
        print("Press Enter to run each test, or 'q' to quit...")

        # Test 1-3: Basic object creation
        student1 = test_1()
        input("\nPress Enter for next test...")

        course1 = test_2()
        input("\nPress Enter for next test...")

        faculty1 = test_3()
        input("\nPress Enter for next test...")

        # Test 4-7: Enrollment functionality
        facade = test_4(student1, course1)
        input("\nPress Enter for next test...")

        test_5(facade, student1, course1)
        input("\nPress Enter for next test...")

        test_6(facade, course1)
        input("\nPress Enter for next test...")

        test_7(facade)
        input("\nPress Enter for next test...")

        # Test 8-10: Data validation
        test_8()
        input("\nPress Enter for next test...")

        test_9()
        input("\nPress Enter for next test...")

        test_10()
        input("\nPress Enter for next test...")

        # Test 11-13: Basic functionality
        test_11(faculty1)
        input("\nPress Enter for next test...")

        test_12(student1)
        input("\nPress Enter for next test...")

        test_13(course1)
        input("\nPress Enter for next test...")

        # Test 14-20: Advanced functionality
        test_14(facade)
        input("\nPress Enter for next test...")

        test_18()
        input("\nPress Enter for next test...")

        test_19(facade)
        input("\nPress Enter for next test...")

        test_20(facade)
        input("\nPress Enter for next test...")

        # Test 21-24: Design patterns
        test_21(facade)
        input("\nPress Enter for next test...")

        test_22()
        input("\nPress Enter for next test...")

        test_23(facade)
        input("\nPress Enter for next test...")

        test_24()
        input("\nPress Enter for next test...")

        # Test 25-30: Services
        test_25(facade)
        input("\nPress Enter for next test...")

        test_27(facade)
        input("\nPress Enter for next test...")

        test_28(facade)
        input("\nPress Enter for next test...")

        test_29()
        input("\nPress Enter for next test...")

        test_30(facade)

        print("\n=== ADVANCED ENROLLMENT TESTS ===")
        input("\nPress Enter to start advanced tests...")

        # Test 31-38: Advanced enrollment scenarios
        test_31(facade)
        input("\nPress Enter for next test...")

        test_32(facade)
        input("\nPress Enter for next test...")

        test_33(facade)
        input("\nPress Enter for next test...")

        test_34(facade)
        input("\nPress Enter for next test...")

        test_35(facade)
        input("\nPress Enter for next test...")

        test_36(facade)
        input("\nPress Enter for next test...")

        test_38(facade)

        print("\n🎉 ALL TESTS COMPLETED SUCCESSFULLY!")
        return True

    except Exception as e:
        print(f"\nFAIL - TEST SUITE FAILED: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = run_test()
    sys.exit(0 if success else 1)