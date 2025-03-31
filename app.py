from main import get_breakfast, get_lunch, get_dinner
from flask import Flask, request, g, redirect, url_for, render_template, flash, session
from sqlite3 import dbapi2 as sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
import matplotlib.pyplot as plt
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
        
def get_BMR(height: int, weight: int, age: int, activity: int, gender: str) -> float:
    """
    helper function to calculate basal metabolic rate using the Mifflin-St Jeor equation

    :param height: The user's height in inches
    :param weight: The user's weight in pounds
    :param age: The user's age in years
    :param activity: The user's activity level, rated 1-5
    :param gender: The user's gender, either male or female
    :return: An estimate of the user's BMR
    """
    BMR = 0
    if gender == "Female":
        BMR = 655 + (weight * 4.35 ) + (4.7 * height) - (4.7 * age)
    else:
        BMR = 66 + (6.23 * weight) + (12.7 * height) - (6.8 * age)
    if activity == 1:
        return BMR * 1.2
    elif activity == 2:
        return BMR * 1.375
    elif activity == 3:
        return BMR * 1.55
    elif activity == 4:
        return BMR * 1.725
    elif activity == 5:
        return BMR * 1.9


@app.route('/survey', methods=['GET', 'POST'])
def survey():
    bmr = None
    if request.method == 'POST':
        try:
            height = int(request.form['height'])
            weight = int(request.form['weight'])
            age = int(request.form['age'])
            activity = int(request.form['activity'])
            gender = request.form['gender']
            session['bmr'] = get_BMR(height, weight, age, activity, gender)
        except ValueError:
            bmr = "Invalid input"
    return render_template('survey.html', bmr=bmr)

def generate_graph(calories: int, fat: int, carbs: int, protein: int):
    """
    This function will take a user's caloric intake information and create a graph

    :param calories: The amount of calories the user has consumed today
    :param fat: The amount(g) of fat that a user has consumed today
    :param carbs: The amount(g) of carbs that a user has consumed today
    :param protein: The amount(g) of protein that a user has consumed today
    :return:
    """
    user_bmr = session['bmr']
    remaining_carbs = 0
    remaining_fat = 0
    remaining_protein = 0
    # Data for the donut chart
    sizes = [carbs, remaining_carbs, fat, remaining_fat, protein, remaining_protein]
    labels = ['Carbs', 'Carbs Remaining', 'Fat', 'Fat Remaining', 'Protein', 'Protein Remaining']
    colors = ['green', 'white', 'red', 'white', 'blue', 'white']

    # Create a figure and axis
    fig, ax = plt.subplots()

    # Create the donut chart
    ax.pie(sizes, labels=labels, colors=colors, wedgeprops=dict(width=0.45))

    # Add a title
    ax.set_title('Macronutrient Intake')

    # Equal aspect ratio ensures that pie is drawn as a circle
    ax.axis('equal')
    #find some way to save image
    plt.show()

BREAKFAST = get_breakfast()
LUNCH = get_lunch()
DINNER = get_dinner()
@app.route('/')
def menu_concept():
    if 'username' not in session:
        return redirect("/login")
    username = session['username']
    return render_template('home.html', breakfast=BREAKFAST, lunch=LUNCH, dinner=DINNER, username=username)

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
    # error message to display if login is invalid
    error = None
    if request.method == 'POST':
        # initialize database and retrieve username and password info
        db = get_db()
        username = request.form.get("username")
        poss_user = db.execute('SELECT username, password FROM account_info WHERE username=?',
                               [username])
        account_info = poss_user.fetchone()
        # check the info exists (username exists) and that hashed password equals given pass
        if account_info and check_password_hash(account_info[1], request.form.get("password")):
            # if login is right, add username to the session and redirect to home
            # create session via the username
            session['username'] = username
            flash('You were logged in')
            return redirect(url_for('menu_concept'))
        # account info doesn't exist or password is incorrect
        else:
            error = 'Invalid username or password'
    return render_template('login.html', error=error)

@app.route('/register-redir', methods=["GET", "POST"])
# redirect to a new page where a user can register
def register_form():
    return render_template("register.html")
@app.route('/register', methods=["POST"])
# registers a user if their information is unique
def register():
    # initialize db and get any account with the given username or email
    db = get_db()
    username = request.form.get("username")
    email = request.form.get("email")
    input_info = db.execute('SELECT username, email FROM account_info WHERE username=? OR email=?',
                            [username, email])
    possible_user = input_info.fetchall()

    # if db information on given user/email exists, find which specific one is taken
    if possible_user:
        # if multiple rows given, different accounts have username and email given, so immediately give error
        if len(possible_user) > 1:
            return render_template("register.html", error="Username and email already taken")
        else:
            # create an error_message that will add username or email, depending on which one is taken.
            error_message = ""
            # loop through each column and check if the value is either username or email or both
            for column in possible_user[0]:
                if column == username:
                    error_message += "username "
                elif column == email:
                    error_message += "email "
            error_message += "already taken."
        return render_template("register.html", error=error_message)
    else:
        # if retrieved db data is none, account doesn't exist and can be added/ register
        hash_pass = generate_password_hash(request.form.get("password"))
        db.execute('INSERT INTO account_info (username, password, email) VALUES (?, ?, ?)',
               [request.form.get("username"), hash_pass, request.form.get("email")])
        db.commit()
        return redirect(url_for("login"))
@app.route('/logout')
def logout():
    # pop the username session
    session.pop('username', None)
    flash('You were logged out')
    return redirect(url_for('login'))
