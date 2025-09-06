from business.models.faculty import Faculty

# memory list of faculty members 
faculty_members = [
    Faculty(1, "CS", "akash@sandeepa.lk", "077-12345678"),
    Faculty(2, "Maths", "shamila@sandeepa.lk", "077-87654321"),
]


def get_all_faculty():
    return faculty_members


def get_faculty_by_id(faculty_id):
    for f in faculty_members:
        if getattr(f, 'id', None) == faculty_id:
            return f
    return None


def add_faculty(faculty_obj):
    faculty_members.append(faculty_obj)
    print(f"[DATA] Faculty added: {faculty_obj.name} (ID: {faculty_obj.id})")


def remove_faculty(faculty_id):
    global faculty_members
    faculty_members = [f for f in faculty_members if getattr(f, 'id', None) != faculty_id]
    print(f"[DATA] Faculty with ID {faculty_id} removed.")
