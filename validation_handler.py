def validation(username,password,role):
    if not username:
        return "username is required"
    if not password:
        return "password is required"
    if len(password)<6:
        return "password must be more then 6 characters"
    if len(username)<3:
        return "username must be more then 3 characters"
    if not role:
        return "role is required"
    role=role.lower()
    if role not in["admin","user"]:
        return "Invalid role"   
    return None