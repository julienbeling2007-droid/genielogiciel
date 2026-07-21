"""
Script d'initialisation de la base de donnees Wirewise Tech.
A executer une seule fois : python init_db.py
"""

import sqlite3
import os
from werkzeug.security import generate_password_hash

DATABASE = 'wirewise.db'

# Remove old database if it exists
if os.path.exists(DATABASE):
    os.remove(DATABASE)
    print("Ancienne base de donnees supprimee.")

conn = sqlite3.connect(DATABASE)
cursor = conn.cursor()

# Create users table
cursor.execute('''
    CREATE TABLE users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL UNIQUE,
        password TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE
    )
''')

# Test data
users_data = [
    ('admin', 'Wirewise2024!', 'admin@wirewise.tech'),
    ('client1', 'Wirewise2024!', 'client1@entreprise.fr'),
    ('client2', 'Wirewise2024!', 'client2@societe.com'),
    ('demo', 'Wirewise2024!', 'demo@wirewise.tech'),
]

for username, plain_password, email in users_data:
    hashed = generate_password_hash(plain_password, method='pbkdf2:sha256')
    cursor.execute(
        'INSERT INTO users (username, password, email) VALUES (?, ?, ?)',
        (username, hashed, email)
    )
    print(f"   Utilisateur cree : {username} ({email})")

conn.commit()
conn.close()

print("\nBase de donnees 'wirewise.db' initialisee avec succes !")
print("   Mot de passe pour tous les comptes : Wirewise2024!")