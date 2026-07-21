import sqlite3
import os
from flask import Flask, render_template, request, redirect, url_for, flash, session, g
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.urandom(24)
DATABASE = 'wirewise.db'


# ─── Database Helpers ───────────────────────────────────────────────────────

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db


def query_db(query, args=(), one=False):
    cur = get_db().execute(query, args)
    rv = cur.fetchall()
    cur.close()
    return (rv[0] if rv else None) if one else rv


def init_db():
    with app.app_context():
        db = get_db()
        with app.open_resource('schema.sql', mode='r') as f:
            db.cursor().executescript(f.read())
        db.commit()
        print("Base de donnees initialisee avec succes.")


@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()


# ─── Routes ─────────────────────────────────────────────────────────────────

@app.route('/')
def index():
    return render_template('index.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        if not username or not password:
            flash('Veuillez saisir votre nom d\'utilisateur et votre mot de passe.', 'warning')
            return redirect(url_for('login'))

        user = query_db(
            'SELECT * FROM users WHERE username = ?',
            (username,), one=True
        )

        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            flash('Bienvenue, ' + user['username'] + ' ! Vous etes maintenant connecte.', 'success')
            return redirect(url_for('index'))
        else:
            flash('Nom d\'utilisateur ou mot de passe incorrect.', 'danger')
            return redirect(url_for('login'))

    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    flash('Vous avez ete deconnecte.', 'info')
    return redirect(url_for('index'))


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')

        if not all([username, email, password, confirm_password]):
            flash('Veuillez remplir tous les champs obligatoires.', 'warning')
            return redirect(url_for('register'))

        if password != confirm_password:
            flash('Les mots de passe ne correspondent pas. Veuillez verifier.', 'danger')
            return redirect(url_for('register'))

        if len(password) < 8:
            flash('Le mot de passe doit contenir au moins 8 caracteres.', 'danger')
            return redirect(url_for('register'))

        existing_user = query_db('SELECT * FROM users WHERE username = ?', (username,), one=True)
        if existing_user:
            flash('Ce nom d\'utilisateur est deja utilise. Veuillez en choisir un autre.', 'danger')
            return redirect(url_for('register'))

        existing_email = query_db('SELECT * FROM users WHERE email = ?', (email,), one=True)
        if existing_email:
            flash('Cette adresse email est deja associee a un compte.', 'danger')
            return redirect(url_for('register'))

        try:
            hashed_password = generate_password_hash(password, method='pbkdf2:sha256')
            db = get_db()
            db.execute(
                'INSERT INTO users (username, password, email) VALUES (?, ?, ?)',
                (username, hashed_password, email)
            )
            db.commit()
            flash('Votre compte a ete cree avec succes ! Vous pouvez maintenant vous connecter.', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            flash('Une erreur est survenue lors de la creation du compte. Veuillez reessayer.', 'danger')
            return redirect(url_for('register'))

    return render_template('register.html')


@app.route('/contact', methods=['POST'])
def contact():
    nom = request.form.get('nom', '').strip()
    email = request.form.get('email', '').strip()
    sujet = request.form.get('sujet', '').strip()
    message = request.form.get('message', '').strip()

    if not all([nom, email, sujet, message]):
        flash('Veuillez remplir tous les champs du formulaire.', 'warning')
        return redirect(url_for('index') + '#contact')

    flash('Merci ' + nom + ' ! Votre message a bien ete envoye. Nous vous contacterons sous peu.', 'success')
    return redirect(url_for('index') + '#contact')


# ─── Entry Point ────────────────────────────────────────────────────────────

if __name__ == '__main__':
    if not os.path.exists(DATABASE):
        init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)