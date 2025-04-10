from fontTools.misc.filenames import userNameToFileName

from main import get_breakfast, get_lunch, get_dinner
from flask import Flask, request, g, redirect, url_for, render_template, flash, session
from sqlite3 import dbapi2 as sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
import matplotlib

matplotlib.use('Agg')  # for apple computers to generate a graph
import matplotlib.pyplot as plt
import os
import time
import random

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
        BMR = 655 + (weight * 4.35) + (4.7 * height) - (4.7 * age)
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
    '''func: survey: takes user info after first login and stores it in database,
    then brings user to homepage.'''
    bmr = None

    # establish connection to database
    db = get_db()
    if request.method == 'POST':
        try:
            # gather inputted info
            height = (int(request.form['feet']) * 12) + int(request.form['inches'])
            weight = int(request.form['weight'])
            age = int(request.form['age'])
            activity = int(request.form['activity'])
            gender = request.form['gender']

            # call helper function to set bmr, and access user_id to be able to reference into other table
            bmr = get_BMR(height, weight, age, activity, gender)
            row = db.execute('SELECT id FROM account_info WHERE username = ?', (session['username'],)).fetchone()
            user = row['id']
            # add bmr info into the other table and save
            db.execute('INSERT INTO survey_info (user_id, bmr) VALUES (?, ?)', (user, bmr))
            db.commit()
            flash('Your BMR was saved!')

            # bring user to homepage
            return redirect(url_for('meal_maker'))

        # if invalid calc, keep them on the page to insert correct format
        except ValueError:
            bmr = "Invalid input"
    return render_template('survey.html', bmr=bmr)


def generate_graph(calories: int, fat: int, carbs: int, protein: int):
    """
    Generates and saves a donut chart representing the user's macronutrient intake.

    :param calories: The amount of calories the user has consumed today
    :param fat: The amount(g) of fat that a user has consumed today
    :param carbs: The amount(g) of carbs that a user has consumed today
    :param protein: The amount(g) of protein that a user has consumed today
    :return:
    """
    db = get_db()
    row = db.execute('SELECT id FROM account_info WHERE username = ?', (session['username'],)).fetchone()
    correct_id = row['id']
    bmr_row = db.execute('SELECT bmr FROM survey_info WHERE user_id = ?', (correct_id,)).fetchone()
    user_bmr = bmr_row['bmr']
    remaining_carbs = (user_bmr * 0.5 / 4) - carbs
    remaining_fat = (user_bmr * 0.2 / 9) - fat
    remaining_protein = (user_bmr * 0.3 / 4) - protein

    # Ensure remaining values are non-negative
    remaining_carbs = max(0, remaining_carbs)
    remaining_fat = max(0, remaining_fat)
    remaining_protein = max(0, remaining_protein)

    # Data for the donut chart
    sizes = [carbs, remaining_carbs, fat, remaining_fat, protein, remaining_protein]
    labels = ['Carbs', 'Carbs Remaining', 'Fat', 'Fat Remaining', 'Protein', 'Protein Remaining']
    colors = ['green', 'white', 'red', 'white', 'blue', 'white']

    # Create a figure and axis
    fig, ax = plt.subplots()
    ax.pie(sizes, labels=labels, colors=colors, wedgeprops={'linewidth': .5, 'edgecolor': 'black'})
    ax.set_title('Macronutrient Intake')
    ax.axis('equal')

    # Save the image
    graph_path = os.path.join('static', 'progress_chart.png')
    plt.savefig(graph_path)
    plt.close()


# constant lists of meals scraped from the sodexo website
BREAKFAST = get_breakfast()
LUNCH = get_lunch()
DINNER = get_dinner()


@app.route('/')
def meal_maker():
    '''func: meal_maker: sets session constants and loads homepage if user is logged in'''

    # check if user is logged in
    if session.get('username') == None:
        return redirect("/login")

    # set session variables
    session['daily_cals'] = session.get('daily_cals', 0)
    session['daily_fats'] = session.get('daily_fats', 0)
    session['daily_protein'] = session.get('daily_protein', 0)
    session['daily_carbs'] = session.get('daily_carbs', 0)

    filter_input = request.args.get('food_filter', '')

    breakfast_meals = maker_helper(BREAKFAST, filter_input)
    lunch_meals = maker_helper(LUNCH, filter_input)
    dinner_meals = maker_helper(DINNER, filter_input)

    # load in the menus with scraped data from sodexo
    return render_template('home.html', breakfast=breakfast_meals, lunch=lunch_meals, dinner=dinner_meals,
                           username=session.get('username'), filter_input=filter_input)


def maker_helper(foods: [dict], filter_input):

    # initialize list to store meal items
    premade_meals = []

    # get bmr of user to relate meals to individual
    db = get_db()
    row = db.execute('SELECT id FROM account_info WHERE username = ?', (session['username'],)).fetchall()[0]
    correct_id = row['id']
    bmr_row = db.execute('SELECT bmr FROM survey_info WHERE user_id = ?', (correct_id,)).fetchall()[0]
    user_bmr = int(bmr_row['bmr'])

    # switch caloric goal if user wants a snack
    if filter_input == 'snack':
        needed_cals = (user_bmr / 3) / 2
    else:
        needed_cals = (user_bmr / 3)

    # while loop breaks when 6 successful meals are located or when 2500 tries yields less than 6
    attempts = 0
    while len(premade_meals) < 6 and attempts < 2500:
        attempts += 1

        # store the total meal stats
        meal = []
        food_counts = {}
        total_cals = 0
        total_protein = 0
        total_carbs = 0
        total_fats = 0

        high_protein = []
        high_carb = []
        high_fat = []
        low_calorie = []
        vegetables = []

        for food in foods:
            if food['protein'].split('g')[0] > 15:
                high_protein.append(food)
            if food['carbohydrates'].split('g')[0] > 20:
                high_carb.append(food)
            if food['fats'].split('g')[0] > 8:
                high_fat.append(food)
            if food['calories'] < 200:
                low_calorie.append(food)
            if bool(food['Vegetable']):
                vegetables.append(food)

        # while there is still room in the meal for another item
        while total_cals < needed_cals * .9:
            if filter_input == 'high_protein':
                if len(meal) < 2:
                    index = random.randint(0, len(vegetables) - 1)
                    veggie = vegetables[index]
                    meal.append(veggie['name'])
                    total_cals += int(veggie['cals'])
                    total_fats += int(veggie['fats'].split('g')[0])
                    total_carbs += int(veggie['carbohydrates'].split('g')[0])
                    total_protein += int(veggie['protein'].split('g')[0])
                else:

            elif filter_input == 'high_carb':
            elif filter_input == 'high_fat':
            else:
            # get a random index to go select a random food item
            index = random.randint(0, len(foods) - 1)
            item = foods[index]

            # get numerical values of macros and other qualities
            cals = int(item['calories'])
            protein = int(item['protein'].split('g')[0])
            carbs = int(item['carbohydrates'].split('g')[0])
            fat = int(item['fats'].split('g')[0])
            vegetable = bool(item['Vegetable'])

            # condition checks that first item is a vegetable
            while len(meal) < 1:
                if not vegetable:
                    break
                else:
                    meal.append(item['name'])
                    total_cals += cals
                    total_protein += protein
                    total_fats += fat
                    total_carbs += carbs
                    break

            # after the first food item, get meal item based on preference


            if item['name'] in food_counts and food_counts[item['name']] >= 2:
                continue

            # if the food matches the criteria, add the food to the meal
            if total_cals + int(item['calories']) < needed_cals:
                if item['name'] in food_counts:
                    food_counts[item['name']] += 1
                    meal[meal.index(item['name'])] = f"2 {item['name']}"
                else:
                    food_counts[item['name']] = 1
                    meal.append(item['name'])

                total_cals += cals
                total_protein += protein
                total_fats += fat
                total_carbs += carbs

                # if both are met, add the meal to the menu
                if total_cals > needed_cals * .7:
                    macros = [total_cals, total_carbs, total_protein, total_fats]
                    meal.append(macros)
                    premade_meals.append(meal)
                    break

    return premade_meals


@app.route('/create')
def display_items():
    '''func: display_items: displays items on create tab based on the time of day '''

    # weekend check for if there is a breakfast menu. if there is breakfast, it is a weekday
    if len(BREAKFAST) > 0:
        # after 3pm show dinner
        if get_time() >= 15:
            return render_template('create.html', meal=DINNER)
        # between 9am and 3pm, show lunch
        elif get_time() < 15 and get_time() > 9:
            return render_template("create.html", meal=LUNCH)
        # before 9am, show breakfast
        elif get_time() <= 9:
            return render_template('create.html', meal=BREAKFAST)
    else:
        # before 1pm, show brunch
        if get_time() < 13:
            return render_template("create.html", meal=LUNCH)
        # after 1pm show weekend dinner
        elif get_time() >= 13:
            return render_template('create.html', meal=DINNER)


def get_time():
    '''func: get_time: helper method that uses time library to get local time
    return: int of the hour of the day in 24 hour time '''
    cur = time.localtime()

    # index the datetime object to get the hour and return
    cur = cur[3]
    return cur


@app.route('/added_meal', methods=['POST', 'GET'])
def added_meal():
    '''func: added_meal: gets data from form to set daily macros and calories
    return: a view of the daily progress tag where the days progress '''

    # if there are no session values set yet, set initial values to 0
    if not session.get('daily_cals'):
        session['daily_cals'] = 0
        session['daily_fats'] = 0
        session['daily_protein'] = 0
        session['daily_carbs'] = 0

    # get forms data (updated by java) and if no value, default at 0
    cals = int(request.form['h_cals'])
    carbs = int(request.form['h_carbs'])
    fats = int(request.form['h_fats'])
    protein = int(request.form['h_protein'])
    print(f"Protein {protein}, Calories {cals}, Carbs {carbs}, Fats {fats}")

    print(f"cals = {cals}")

    # set daily session variables
    session['daily_cals'] += cals
    session['daily_fats'] += fats
    session['daily_protein'] += protein
    session['daily_carbs'] += carbs

    print(session['daily_cals'])

    return redirect(url_for('progress'))


@app.route('/login', methods=['POST', 'GET'])
def login():
    # error message to display if login is invalid
    error = None
    # check for user to click login with post method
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
            return redirect(url_for('meal_maker'))
        # account info doesn't exist or password is incorrect
        else:
            error = 'Invalid username or password'
    return render_template('login.html', error=error)


@app.route('/register-redir', methods=["GET", "POST"])
def register_form():
    '''func: register: bring user to the register page'''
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
        session['username'] = username
        return redirect(url_for("survey"))


@app.route('/logout')
def logout():
    # pop the username session
    session.pop('username', None)
    flash('You were logged out')
    return redirect(url_for('login'))


@app.route('/progress', methods=['GET'])
def progress():
    """Display daily progress along with a macronutrient intake graph."""
    generate_graph(
        session.get('daily_cals'),
        session.get('daily_fats'),
        session.get('daily_carbs'),
        session.get('daily_protein'),
    )

    db = get_db()
    row = db.execute('SELECT id FROM account_info WHERE username = ?', (session['username'],)).fetchone()
    correct_id = row['id']
    bmr_row = db.execute('SELECT bmr FROM survey_info WHERE user_id = ?', (correct_id,)).fetchone()
    user_bmr = int(bmr_row['bmr'])
    needed_protein = int((user_bmr * 0.3) / 4)
    needed_carbs = int((user_bmr * 0.5) / 4)
    needed_fats = int((user_bmr * 0.2) / 9)
    return render_template("progress.html", graph_url="/static/progress_chart.png", user_bmr=user_bmr,
                           needed_protein=needed_protein, needed_fats=needed_fats, needed_carbs=needed_carbs)


@app.route('/profile', methods=['GET'])
def profile():
    return render_template('profile.html', username=session.get('username'))
