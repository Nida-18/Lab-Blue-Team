import os
import csv
import random
import secrets
import string
from argon2 import PasswordHasher

ph = PasswordHasher()

def generate_random_password(length=12):
    alphabet = string.ascii_letters + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(length))

def generate_lab_data():
    csv_data = []
    
    # 1. Admin with "Sensitive" IDOR data
    admin_pw = "Admin123!"
    admin_secret = "INTERNAL_BACKUP_KEY: BlueTeamVault2026! (Location: /admin/backups)"
    
    users = [
        ('admin', ph.hash(admin_pw), 'admin', 'admin@company.corp', admin_secret)
    ]
    csv_data.append(['admin', admin_pw, 'admin', 'admin@company.corp', admin_secret])

    # 2. Guest user
    guest_pw = "Guest123!"
    guest_note = "Welcome! Remember to change your password every 90 days."
    users.append(('guest', ph.hash(guest_pw), 'user', 'guest@company.corp', guest_note))
    csv_data.append(['guest', guest_pw, 'user', 'guest@company.corp', guest_note])

    # 3. 98 Randomized Employees
    first_names = ["John", "Jane", "Alex", "Sam", "Chris", "Pat", "Terry", "Jordan"]
    roles = ["Developer", "HR", "Sales", "Marketing", "Intern", "Finance"]

    for i in range(1, 99):
        f = random.choice(first_names)
        username = f"{f.lower()}{i}"
        raw_password = generate_random_password()
        role = random.choice(roles)
        note = "Standard employee record. No restricted data."
        
        users.append((username, ph.hash(raw_password), role, f"{username}@company.corp", note))
        csv_data.append([username, raw_password, role, f"{username}@company.corp", note])

    # 4. Create SQL with 'secret_note' column
    sql_header = """CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    role TEXT NOT NULL,
    email TEXT NOT NULL,
    secret_note TEXT NOT NULL
);\n\n"""

    values_list = [f"('{u[0]}', '{u[1]}', '{u[2]}', '{u[3]}', '{u[4]}')" for u in users]
    sql_content = sql_header + "INSERT INTO users (username, password, role, email, secret_note) VALUES \n" + ",\n".join(values_list) + ";"

    with open("init_db.sql", "w") as f:
        f.write(sql_content)

    with open("users_cleartext.csv", "w", newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['username', 'password', 'role', 'email', 'secret_note'])
        writer.writerows(csv_data)

if __name__ == "__main__":
    generate_lab_data()