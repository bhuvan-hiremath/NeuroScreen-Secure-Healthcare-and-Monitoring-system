# modelapp/roles.py
def get_user_role(user):
    if not user.is_authenticated:
        return None
    if hasattr(user, "doctor_profile"):
        return "doctor"
    if hasattr(user, "caretaker_profile"):
        return "caretaker"
    return "patient"