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
    db = get_db()
    if request.method == 'POST':
        try:
            # gather inputted info
            height = int(request.form['height'])
            weight = int(request.form['weight'])
            age = int(request.form['age'])
            activity = int(request.form['activity'])
            gender = request.form['gender']

            # call helper function to set bmr, and access user_id to be able to reference into other table
            bmr = get_BMR(height, weight, age, activity, gender)
            user = session['user_id']

            # add bmr info into the other table and save
            db.execute('INSERT INTO survey_info (user_id, bmr) VALUES (?, ?)', (user, bmr))
            db.commit()
            flash('Your BMR was saved!')

            # bring user to homepage
            return redirect(url_for('menu_concept'))

        # if invalid calc, keep them on the page to insert correct format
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
    if not session.get('logged_in'):
        return redirect("/login")

    session['daily_cals'] = 0
    session['daily_fats'] = 0
    session['daily_proteins'] = 0
    session['daily_carbs'] = 0

    return render_template('home.html', breakfast=BREAKFAST, lunch=LUNCH, dinner=DINNER)

@app.route('/create')

def display_items():
    print("Hello World")
    print (get_time())
    if len(BREAKFAST) > 0:
        if get_time() >= 15:
            return render_template('create.html', meal=DINNER)
        elif get_time() < 15 and get_time() > 9:
            return render_template("create.html", meal=LUNCH)
        elif get_time() <= 9:
            return render_template('create.html', meal=BREAKFAST)
    else:
        if get_time() < 13:
            return render_template("create.html", meal=LUNCH)
        elif get_time() >= 13:
            return render_template('create.html', meal=DINNER)

def get_time():
    cur = time.localtime()
    cur = cur[3]
    return cur

@app.route('/added_meal', methods=['POST', 'GET'])
def added_meal():
    if not session.get('daily_cals'):
        session['daily_cals'] = 0
        session['daily_fats'] = 0
        session['daily_proteins'] = 0
        session['daily_carbs'] = 0

    # get forms data (updated by java) and if no value, default at 0
    cals = int(request.form.get('h_cals', 0))
    carbs = int(request.form.get('h_carbs', 0))
    fats = int(request.form.get('h_fats', 0))
    proteins = int(request.form.get('h_proteins', 0))

    print(f"cals = {cals}")

    # create daily session variable to be referencable
    session['daily_cals'] += cals
    session['daily_fats'] += fats
    session['daily_proteins'] += proteins
    session['daily_carbs'] += carbs

    print(session['daily_cals'])

    return redirect(url_for('progress'))

@app.route('/progress', methods=['POST', 'GET'])
def progress():
    print(session['daily_cals'])
    return render_template("progress.html")
@app.route('/login', methods=['POST', 'GET'])
def login():
    error = None
    db = get_db()

    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = db.execute('SELECT * FROM account_info WHERE username = ?', (username,)).fetchone()
        if request.form['username'] != app.config['USERNAME']:
            error = 'Invalid username'
        elif not check_password_hash(user['password'], password):
            error = 'Invalid password'
        else:
            session['logged_in'] = True
            session['user_id'] = user['id']
            flash('You were logged in')
            return redirect(url_for('menu_concept'))
    return render_template('login.html', error=error)

@app.route('/register-redir', methods=["GET", "POST"])
def register_form():
    return render_template("register.html")
@app.route('/register', methods=["POST"])
def register():
    db = get_db()

    # store username to reference for session
    username = request.form.get("username")

    # hash the password and insert user info into account_info table
    hash_pass = generate_password_hash(request.form.get("password"))
    db.execute('INSERT INTO account_info (username, password, email) values (?, ?, ?)',
               [request.form.get("username"), hash_pass, request.form.get("email")])
    db.commit()
    # save user_id in the session for new users
    user = db.execute('SELECT * FROM account_info WHERE username = ?', (username,)).fetchone()
    session['user_id'] = user['id']
    session['logged_in'] = True
    return redirect(url_for("survey"))
@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    flash('You were logged out')
    return redirect(url_for('login'))
