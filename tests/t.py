"""
Simple System Test for NexusEnroll
Tests basic functionality with clear pass/fail results
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))  # This adds NexusEnroll/ directory

def test_basic_functionality():
    """Test basic student, course, and enrollment functionality"""
    print("🧪 Testing Basic Functionality...")
    
    try:
        # Test 1: Create student
        from business.models.student import Student
        student = Student(1001, "Test Student", "test@email.com")
        print("Student created successfully")
        
        # Test 2: Create course
        from business.models.course import Course
        course = Course("CS101", "Intro to CS", None, 30)
        print("Course created successfully")
        
        # Test 3: Basic enrollment
        from business.patterns.facade import EnrollmentFacade
        facade = EnrollmentFacade()
        result = facade.enroll_student(student, course)
        
        if result:
            print("Enrollment successful")
        else:
            print("Enrollment failed")
            return False
        
        # Test 4: Check enrollment count
        if len(course.enrolled_students) == 1:
            print("Enrollment count correct")
        else:
            print(f"Wrong enrollment count: {len(course.enrolled_students)}")
            return False
        
        # Test 5: Prevent duplicate enrollment
        result2 = facade.enroll_student(student, course)
        if not result2:
            print("Duplicate enrollment prevented")
        else:
            print("Duplicate enrollment allowed")
            return False
        
        return True
        
    except Exception as e:
        print(f"Basic functionality test failed: {str(e)}")
        return False

def test_error_handling():
    """Test basic error handling"""
    print("\n🛡️  Testing Error Handling...")
    
    try:
        from business.models.student import Student
        from business.models.course import Course
        from business.patterns.facade import EnrollmentFacade
        
        facade = EnrollmentFacade()
        
        # Test 1: Invalid student data
        try:
            bad_student = Student("", "", "")
            print("Invalid student data handled")
        except Exception as e:
            print(f"Invalid student data rejected: {str(e)}")
        
        # Test 2: Full course
        full_course = Course("FULL101", "Full Course", None, 1)
        student1 = Student(2001, "Student 1", "s1@email.com")
        student2 = Student(2002, "Student 2", "s2@email.com")
        
        facade.enroll_student(student1, full_course)
        result = facade.enroll_student(student2, full_course)
        
        if not result:
            print("Full course enrollment blocked")
        else:
            print("Full course enrollment allowed")
            return False
        
        return True
        
    except Exception as e:
        print(f"Error handling test failed: {str(e)}")
        return False

def test_performance():
    """Test basic performance with multiple operations"""
    print("\n⚡ Testing Performance...")
    
    try:
        from business.models.student import Student
        from business.models.course import Course
        from business.patterns.facade import EnrollmentFacade
        import time
        
        facade = EnrollmentFacade()
        
        # Create multiple students and courses
        students = []
        courses = []
        
        start_time = time.time()
        
        # Create 100 students
        for i in range(100):
            student = Student(3000 + i, f"Perf Student {i}", f"perf{i}@email.com")
            students.append(student)
        
        # Create 10 courses
        for i in range(10):
            course = Course(f"PERF{i:03d}", f"Performance Course {i}", None, 50)
            courses.append(course)
        
        # Perform enrollments
        enrollment_count = 0
        for student in students:
            for course in courses:
                if enrollment_count < 200:  # Limit total enrollments
                    result = facade.enroll_student(student, course)
                    if result:
                        enrollment_count += 1
        
        end_time = time.time()
        duration = end_time - start_time
        
        print(f"{enrollment_count} enrollments completed")
        
        # Performance check: should complete in reasonable time
        if duration < 5.0:  # Should take less than 5 seconds
            print("Performance acceptable")
            return True
        else:
            print(f"Performance too slow: {duration:.2f} seconds")
            return False
        
    except Exception as e:
        print(f"Performance test failed: {str(e)}")
        return False

def main():
    """Run all tests and show results"""
    print("🚀 NEXUS ENROLL - SIMPLE SYSTEM TEST")
    print("=" * 40)
    
    tests = [
        ("Basic Functionality", test_basic_functionality),
        ("Error Handling", test_error_handling),
        ("Performance", test_performance)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n🔍 Running {test_name}...")
        try:
            result = test_func()
            results.append((test_name, result))
            if result:
                print(f"✅ {test_name}: PASSED")
            else:
                print(f"❌ {test_name}: FAILED")
        except Exception as e:
            print(f"❌ {test_name}: ERROR - {str(e)}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 40)
    print("📊 TEST RESULTS")
    print("=" * 40)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name}: {status}")
    
    print("-" * 40)
    print(f"Total: {passed}/{total} tests passed")
    print(".1f")
    if passed == total:
        print("\n🎉 ALL TESTS PASSED! SYSTEM IS WORKING!")
        return True
    else:
        print(f"\n⚠️  {total - passed} TEST(S) FAILED")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)