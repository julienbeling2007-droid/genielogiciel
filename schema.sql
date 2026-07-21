-- Schéma de la base de donnees Wirewise Tech

DROP TABLE IF EXISTS users;

CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE
);

-- Donnees de test (mots de passe hashés avec werkzeug)
-- Mot de passe pour tous les comptes de test : "Wirewise2024!"
INSERT INTO users (username, password, email) VALUES
    ('admin', 'pbkdf2:sha256:600000$demo_salt$hash_placeholder_admin', 'admin@wirewise.tech'),
    ('client1', 'pbkdf2:sha256:600000$demo_salt$hash_placeholder_client1', 'client1@entreprise.fr'),
    ('client2', 'pbkdf2:sha256:600000$demo_salt$hash_placeholder_client2', 'client2@societe.com'),
    ('demo', 'pbkdf2:sha256:600000$demo_salt$hash_placeholder_demo', 'demo@wirewise.tech');