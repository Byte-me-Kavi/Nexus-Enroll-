# Admin Model: System administrator with full access privileges
class Admin:
    def __init__(self, admin_id, name, email, contact=""):
        # Admin credentials and identity
        self.id = admin_id
        self.name = name
        self.email = email
        self.contact = contact
        print(f"[INFO] Admin created: {self.name} (ID: {self.id})")

    def __repr__(self):
        return f"Admin(id = {self.id}, name = {self.name})"
