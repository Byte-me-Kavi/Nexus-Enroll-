from business.models.admin import Admin

# memory list of adminis
admins = [
    Admin(admin_id=1, name="Visitha", email="visitha@admin.lk"),
    Admin(admin_id=2, name="Nangi", email="nangi@admin.lk"),
]

def get_all_admins():
    return admins

def get_admin_by_id(admin_id):
    for admin in admins:
        if admin.id == admin_id:
            return admin
    return None

def add_admin(admin):
    admins.append(admin)
    print(f"[DATA] Admin added: {admin.name} (ID: {admin.id})")

def remove_admin(admin_id):
    global admins
    admins = [admin for admin in admins if admin.id != admin_id]
    print(f"[DATA] Admin with ID {admin_id} removed.")
