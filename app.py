from main import get_breakfast, get_lunch, get_dinner
from flask import Flask, request, g, redirect, url_for, render_template, flash, session
from sqlite3 import dbapi2 as sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from flask_session import Session
import os
import time

app = Flask(__name__)

app.config.update(dict(
    DATABASE=os.path.join(app.root_path, 'AthlEats.db'),
    SECRET_KEY='development key',
    USERNAME='admin',
    PASSWORD='default'
))

def connect_db():
    """Connects to the specific database."""
    rv = sqlite3.connect(app.config['DATABASE'])
    rv.row_factory = sqlite3.Row
    return rv


def init_db():
    """Initializes the database."""
    db = get_db()
    with app.open_resource('schema.sql', mode='r') as f:
        db.cursor().executescript(f.read())
    db.commit()


@app.cli.command('initdb')
def initdb_command():
    """Creates the database tables."""
    init_db()
    print('Initialized the database.')


def get_db():
    """Opens a new database connection if there is none yet for the
    current application context.
    """
    if not hasattr(g, 'sqlite_db'):
        g.sqlite_db = connect_db()
    return g.sqlite_db


@app.teardown_appcontext
def close_db(error):
    """Closes the database again at the end of the request."""
    if hasattr(g, 'sqlite_db'):
        g.sqlite_db.close()

BREAKFAST = get_breakfast()
LUNCH = get_lunch()
DINNER = get_dinner()
@app.route('/')
def menu_concept():
    if not session.get('logged_in'):
        return redirect("/login")
    return render_template('home.html', breakfast=BREAKFAST, lunch=LUNCH, dinner=DINNER)

@app.route('/create')

def display_items():
    print("Hello World")
    print (get_time())
    if get_time() >= 15:
        return render_template('create.html', meal=DINNER)
    elif get_time() < 15 and get_time() > 9:
        return render_template("create.html", meal=LUNCH)
    elif get_time() <= 9:
        return render_template('create.html', meal=BREAKFAST)

def get_time():
    cur = time.localtime()
    cur = cur[3]
    return cur

@app.route('/login', methods=['POST', 'GET'])
def login():
    error = None
    db = get_db()
    if request.method == 'POST':
        if request.form['username'] != app.config['USERNAME']:
            error = 'Invalid username'
        elif request.form['password'] != app.config['PASSWORD']:
            error = 'Invalid password'
        else:
            session['logged_in'] = True
            flash('You were logged in')
            return redirect(url_for('breakfast_concept'))
    return render_template('login.html', error=error)

@app.route('/register-redir', methods=["GET", "POST"])
def register_form():
    return render_template("register.html")
@app.route('/register', methods=["POST"])
def register():
    db = get_db()
    hash_pass = generate_password_hash(request.form.get("password"))
    db.execute('INSERT INTO account_info (username, password, email) values (?, ?, ?)',
               [request.form.get("username"), hash_pass, request.form.get("email")])
    return redirect(url_for("login"))
@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    flash('You were logged out')
    return redirect(url_for('login'))
