from business.models.student import Student

# memory list of students
students = [
    Student(student_id=1, name="Videesha", email="videesha@student.lk", contact="077-12345678"),
    Student(student_id=2, name="Chamith", email="chamith@student.lk", contact="077-12345678"),
]

def get_all_students():
    return students

def get_student_by_id(student_id):
    for student in students:
        if student.id == student_id:
            return student
    return None

def add_student(student):
    students.append(student)
    print(f"[DATA] Student added: {student.name} (ID: {student.id})")

def remove_student(student_id):
    global students
    students = [student for student in students if student.id != student_id]
    print(f"[DATA] Student with ID {student_id} removed.")
