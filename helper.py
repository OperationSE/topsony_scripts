def return_users(path: str) -> list[dict]:
    with open(path, 'r') as f:
        content = f.readlines()
        users = []
        for line in content:
            username, password = line.split(":")
            users.append({"username": username, "password": password.strip()})

    return users