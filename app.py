from fontTools.misc.filenames import userNameToFileName

from main import get_breakfast, get_lunch, get_dinner
from flask import Flask, request, g, redirect, url_for, render_template, flash, session
from sqlite3 import dbapi2 as sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
import matplotlib

matplotlib.use('Agg')  # for Apple computers to generate a graph
import matplotlib.pyplot as plt
import os
import time
import random
import datetime
import json
from datetime import date, timedelta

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
    bmr=None

    # establish connection to database
    if request.method == 'POST':
        db = get_db()
        person_id = db.execute('SELECT person_id FROM account_info WHERE username=?',
                               [session.get('username')]).fetchone()
        bmr_info = db.execute('SELECT * FROM survey_info WHERE person_id=?',
                         [person_id['person_id']]).fetchone()
        if request.method == 'POST':
            try:
                # gather inputted info
                height = (int(request.form['feet']) * 12) + int(request.form['inches'])
                height_ft = int(request.form.get('feet'))
                height_in = int(request.form.get('inches'))
                weight = int(request.form['weight'])
                age = int(request.form['age'])
                activity = int(request.form['activity'])
                gender = request.form['gender']

                # call helper function to set bmr, and access user_id to be able to reference into other table
                user_bmr = get_BMR(height, weight, age, activity, gender)
                if bmr_info is None:
                    # add bmr info into the other table and save
                    db.execute('INSERT INTO survey_info (person_id, bmr, height_ft, height_in, gender, age, weight, activity) VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
                               [person_id['person_id'], user_bmr, height_ft, height_in, gender, age, weight, activity])
                    db.commit()
                else:
                    db.execute('UPDATE survey_info SET bmr=?, height_ft=?, height_in=?, gender=?, age=?, weight=?, activity=? WHERE person_id=?',
                               [user_bmr, height_ft, height_in, gender, age, weight, activity, person_id['person_id']])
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
    # retrieve the person_id to link user's BMR
    row = db.execute('SELECT person_id FROM account_info WHERE username = ?', (session['username'],)).fetchone()
    correct_id = row['person_id']
    bmr_row = db.execute('SELECT bmr FROM survey_info WHERE person_id = ?',
    [correct_id]).fetchone()
    # calculate the remaining nutrients needed based on users BMR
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
    if session.get('username') is None:
        return redirect("/login")


    username = session.get('username')
    db = get_db()

    row = db.execute('SELECT person_id FROM account_info WHERE username = ?', (username,)).fetchone()
    if row is None:
        return redirect(url_for('login'))
    correct_id = row['person_id']

    do_not_add = db.execute('SELECT food_name FROM food_preferences WHERE opinion = ? AND person_id = ?', ('dislike', correct_id)).fetchall()

    disliked_foods = []
    for food in do_not_add:
        disliked_foods.append(food['food_name'])

    breakfast_filtered = []
    for food in BREAKFAST:
        if food['name'] not in disliked_foods:
            breakfast_filtered.append(food)

    lunch_filtered = []
    for food in LUNCH:
        if food['name'] not in disliked_foods:
            lunch_filtered.append(food)

    dinner_filtered = []
    for food in DINNER:
        if food['name'] not in disliked_foods:
            dinner_filtered.append(food)

    filter_input = request.args.get('food_filter', '')

    breakfast_meals = maker_helper(breakfast_filtered, filter_input)
    lunch_meals = maker_helper(lunch_filtered, filter_input)
    dinner_meals = maker_helper(dinner_filtered, filter_input)


    # load in the menus with scraped data from sodexo
    return render_template('home.html', breakfast=breakfast_meals, lunch=lunch_meals, dinner=dinner_meals,
                           username=session.get('username'), filter_input=filter_input)


def maker_helper(foods: [dict], filter_input):
    '''func: maker_helper: the main algorithm that creates meals based of Sodexo availability
    param: foods: the menu for one of the meals a day
    param: filter_input: the user's desire for more of a specific macro'''
    # check user is logged in
    if session.get('username') is None:
        return redirect(url_for('login'))

    # initialize list to store meal items
    premade_meals = []

    # get bmr of user to relate meals to individual
    db = get_db()
    row = db.execute('SELECT person_id FROM account_info WHERE username = ?', [session['username']]).fetchone()
    correct_id = row["person_id"]
    bmr_row = db.execute('SELECT bmr FROM survey_info WHERE person_id = ?', [correct_id]).fetchone()
    user_bmr = int(bmr_row['bmr'])

    # switch caloric goal if user wants a snack
    if filter_input == 'snack':
        needed_cals = (user_bmr / 3) / 2
    else:
        needed_cals = (user_bmr / 3)

    # store lists that will categorize food to pull from later
    high_protein = []
    high_carb = []
    high_fat = []
    low_calorie = []
    vegetables = []

    # categorize the food in the main list
    for food in foods:
        calories = int(food['calories'])
        protein = int(food['protein'].split('g')[0])
        carbs = int(food['carbohydrates'].split('g')[0])
        fats = int(food['fats'].split('g')[0])

        # for example if a food is more than 25% protein by calorie, put it in the high_protein list
        if protein > 0 and ((protein * 4) / calories ) * 100 > 25:
            high_protein.append(food)
        if carbs > 0 and ((carbs * 4)/ calories) * 100 > 25:
            high_carb.append(food)
        if  fats > 0 and ((fats * 9) /calories) * 100 > 25:
            high_fat.append(food)
        if int(food['calories']) < 200:
            low_calorie.append(food)
        if bool(food['Vegetable']) and int(food['calories']) < 220:
            vegetables.append(food)

    def get_item(food_list):
        '''func: get_item: retrieves a random item from a list
        param: food_list: the list to choose an item from'''
        # get some item from a list and return it
        index = random.randint(0, len(food_list) - 1)
        item = food_list[index]
        return item

    def create_meal(special_menu):
        '''func: create_meal: makes a meal out of the foods it is provided
        param: special_menu: the menu that is given to the function to make a meal out of'''
        # store the total meal stats
        meal = []
        food_counts = {}
        totals = {'cals': 0, 'protein': 0, 'carbs': 0, 'fats': 0}

        def add_item(food_item, total_macros, food_map):
            '''func: add_item: adds an item to the meal if it is the right fit
            param: food_item: the food that might be added
            param: total_macros: a dictionary storing the whole meal's macros so far
            param: food_map: a dictionary that tracks for repeats'''
            # get the name to see if it is a repeat item
            name = food_item['name']
            if name in food_map:

                # if the item has been suggested twice, don't suggest it a third time
                if food_map[name] == 2:
                    return

                # otherwise if it's in one time, update the map
                elif food_map[name] == 1:
                    food_map[name] += 1
                    index = meal.index(name)

                    # make the meal say 2 of the item instead of appending it twice
                    meal[index] = f"{name} x2"

                    # still account for the macros though
                    total_macros['cals'] += int(food_item['calories'])
                    total_macros['fats'] += int(food_item['fats'].split('g')[0])
                    total_macros['carbs'] += int(food_item['carbohydrates'].split('g')[0])
                    total_macros['protein'] += int(food_item['protein'].split('g')[0])

            # Add item to the meal, display count only if greater than 1
            else:
                food_map[name] = 1
                meal.append(name)
                total_macros['cals'] += int(food_item['calories'])
                total_macros['fats'] += int(food_item['fats'].split('g')[0])
                total_macros['carbs'] += int(food_item['carbohydrates'].split('g')[0])
                total_macros['protein'] += int(food_item['protein'].split('g')[0])

        def add_veggies(cur_meal):
            '''func: add_veggies: adds 2 vegetables to the meal regardless
            param: cur_meal: the empty meal that the vegetables are first added to'''
            # make the first 2 meal items fruits or vegetables
            if len(cur_meal) < 2:
                cur_food = get_item(vegetables)
                add_item(cur_food, totals, food_counts)

        # if invalid filter request, don't run the create_meal helper
        if not special_menu:
            return

        # always add vegetables to each meal
        add_veggies(meal)

        # for the rest of the calories
        while totals['cals'] < needed_cals * .7:

            # get and add items with helpers
            special_food = get_item(special_menu)
            add_item(special_food, totals, food_counts)

        # once the meal is complete, add the macros to display under
        macros = [totals['cals'], totals['carbs'], totals['protein'], totals['fats']]
        meal.append(macros)

        # add meal to the catalog
        premade_meals.append(meal)
        return

    # while loop breaks when 6 successful meals are located or when 250 tries yields less than 6
    attempts = 0
    while len(premade_meals) < 6 and attempts < 250:
        attempts += 1

        # based on filter input, create a meal with a specific menu
        if filter_input == 'high_protein':
            create_meal(high_protein)
        elif filter_input == 'high_carb':
            create_meal(high_carb)
        elif filter_input == 'high_fat':
            create_meal(high_fat)
        else:
            create_meal(foods)
    # finally, return the meal catalog to display on homepage
    return premade_meals

@app.route('/create')
def display_items():
    '''func: display_items: displays items on create tab based on the time of day '''

    username = session.get('username')
    db = get_db()
    row = db.execute('SELECT person_id FROM account_info WHERE username = ?', (username,)).fetchone()
    correct_id = row['person_id']

    do_not_add = db.execute('SELECT food_name FROM food_preferences WHERE opinion = ? AND person_id = ?',
                            ('dislike', correct_id)).fetchall()

    disliked_foods = []
    for food in do_not_add:
        disliked_foods.append(food['food_name'])

    breakfast_filtered = []
    for food in BREAKFAST:
        if food['name'] not in disliked_foods:
            breakfast_filtered.append(food)

    lunch_filtered = []
    for food in LUNCH:
        if food['name'] not in disliked_foods:
            lunch_filtered.append(food)

    dinner_filtered = []
    for food in DINNER:
        if food['name'] not in disliked_foods:
            dinner_filtered.append(food)

    # weekend check for if there is a breakfast menu. if there is breakfast, it is a weekday
    if len(BREAKFAST) > 0:
        # after 3pm show dinner
        if get_time() >= 15:
            return render_template('create.html', meal=dinner_filtered, meal_type = "dinner")
        # between 9am and 3pm, show lunch
        elif get_time() < 15 and get_time() > 9:
            return render_template("create.html", meal=lunch_filtered, meal_type = "lunch")
        # before 9am, show breakfast
        elif get_time() <= 9:
            return render_template('create.html', meal=breakfast_filtered, meal_type = "breakfast")
    else:
        # before 1pm, show brunch
        if get_time() < 13:
            return render_template("create.html", meal=lunch_filtered, meal_type = "breakfast")
        # after 1pm show weekend dinner
        elif get_time() >= 13:
            return render_template('create.html', meal=dinner_filtered, meal_type = "dinner")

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
    db = get_db()
    # get the current date to check if there is already a meal added for today
    cur_date = datetime.datetime.now()
    sql_date = cur_date.strftime("%G") + "-" + cur_date.strftime("%m") + "-" + cur_date.strftime("%d")

    personID_row = db.execute('SELECT person_id FROM account_info WHERE username=?', [session.get('username')])
    personID = (personID_row.fetchone())["person_id"]
    daily_table = db.execute('SELECT * FROM daily_nutrient WHERE day=? AND person_id=?',
                             [sql_date, personID]).fetchone()

    # from the home page add meal, foods is already a list
    if 'foods' in request.form:
        foods = request.form.getlist("foods")

    # from the create form, I need to pass the java string to be a list with loads
    elif 'foods_selected' in request.form:
        food_str = request.form['foods_selected']
        # converts the stringify object (string) back into a list as used in main.py
        foods = json.loads(food_str)
    else:
        foods = []

    print(foods)

    cals = int(request.form['h_cals'])
    carbs = int(request.form['h_carbs'])
    fats = int(request.form['h_fats'])
    protein = int(request.form['h_protein'])
    meal_type = request.form["meal_type"]


    if meal_type == "breakfast":
        meal_to_add = BREAKFAST
    elif meal_type == 'lunch':
        meal_to_add = LUNCH
    else:
        meal_to_add = DINNER


    foods_to_db(meal_to_add, foods)

    # check if a meal for the day has already been added, if not insert meal into table
    if daily_table is None:
        db.execute('INSERT INTO daily_nutrient (day, daily_cals, daily_fats, daily_protein, daily_carbs, person_id) VALUES (?,?,?,?,?,?)',
                   [sql_date, cals, fats, protein, carbs, personID])
        db.commit()
    else:
        cur_data_table = db.execute('SELECT daily_cals,daily_fats,daily_protein,daily_carbs FROM daily_nutrient WHERE day=? AND person_id=? ',
                                    [sql_date, personID])
        cur_data = cur_data_table.fetchone()
        add_cals = cals + int(cur_data["daily_cals"])
        add_fats = fats + int(cur_data["daily_fats"])
        add_protein = protein + int(cur_data["daily_protein"])
        add_carbs = carbs + int(cur_data["daily_carbs"])
        db.execute('UPDATE daily_nutrient SET daily_cals =?, daily_fats =?, daily_protein=?,daily_carbs=? WHERE day=? AND person_id=?',
                   [add_cals, add_fats, add_protein, add_carbs, sql_date,personID])
        db.commit()
    flash("meal was added")
    return redirect(url_for('progress'))

def foods_to_db(meal_of_day: [dict], foods: [str]):
    '''func: foods_to_db: puts foods submitted as eaten into a database to be stored
    param: meal_of_day: the menu (Breakfast, Lunch, Dinner) that should be searched through
    param: foods: the list of names of foods included in an added meal '''
    db = get_db()
    cur_date = datetime.datetime.now()
    sql_date = cur_date.strftime("%G") + "-" + cur_date.strftime("%m") + "-" + cur_date.strftime("%d")
    personID_row = db.execute('SELECT person_id FROM account_info WHERE username=?', [session.get('username')])
    personID = (personID_row.fetchone())["person_id"]

    # home page is returning last element with nutritional information, which won't be added to db
    if type(foods[-1]) == list():
        foods = foods[:-1]

    # go through each item in the meal submitted
    for food in foods:
        repetitions = 1

        # for home menu foods specifically
        if "x2" in food:
            food = food.split("x2")[0].strip()
            repetitions = 2

        correct_item = None

        # go through the menu it was selected from (passed as an arg) and make store the dictionary of food
        for item in meal_of_day:
            if item['name'] == food:
                correct_item = item
                break

        if correct_item == None:
            continue

        # with valid dictionary stored, get nutritional information
        name = correct_item['name']
        cals = int(correct_item['calories'])
        carbs = int(correct_item['carbohydrates'].split('g')[0])
        fats = int(correct_item['fats'].split('g')[0])
        proteins = int(correct_item['protein'].split('g')[0])

        # insert information of food into table that tracks eaten foods
        for i in range(repetitions):
            db.execute('INSERT INTO foods_eaten (person_id, day, food_name, cals, carbs, protein, fats) VALUES (?, ?, ?, ?, ?, ?, ?)'
                       ,(personID, sql_date, name, cals, carbs, proteins, fats, ))
    db.commit()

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
    if error is not None:
        flash(f'{error}')
    return render_template('login.html')


@app.route('/register-redir', methods=["GET", "POST"])
def register_form():
    '''func: register: bring user to the register page'''
    return render_template("register.html")


@app.route('/register', methods=["POST"])
def register():
    # registers a user if their information is unique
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
            flash('Username and email already taken')
            return render_template("register.html")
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
        flash(f'{error_message}')
        return render_template("register.html")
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

@app.route('/delete-account', methods=['POST', 'GET'])
def delete_account():
    # deletes an account from the database
    # retrieve the person_id from account_info table retaining to current session username
    db = get_db()
    password = request.form.get('Password')
    account_del = db.execute('SELECT username, password, person_id FROM account_info WHERE username=?',
                             [session.get('username')]).fetchone()
    # test if the password matches the stored hash password
    if check_password_hash(account_del['password'], password):
        # if matching, delete all info pertaining to this user
        user_id = account_del["person_id"]
        db.execute('DELETE FROM account_info WHERE person_id=?',
                   [user_id])
        db.execute('DELETE FROM survey_info WHERE person_id=?',
                   [user_id])
        db.execute('DELETE FROM daily_nutrient WHERE person_id=?',
                   [user_id])
        db.execute('DELETE FROM foods_eaten WHERE person_id=?',
                   [user_id])
        db.commit()
        # pop username and flash information to user regarding the account successfully being deleted
        session.pop('username')
        flash('Account successfully deleted')
        return redirect(url_for('login'))
    # flash warning if password inputted was wrong
    flash('Invalid Password, Please Try Again')
    return redirect(url_for('profile'))

@app.route('/progress', methods=['GET'])
def progress():
    """Display daily progress along with a macronutrient intake graph."""

    # guard against instant access without logging in
    if session.get('username') is None:
        return redirect("/login")

    # get the current date to retrieve the right daily info
    cur_date = datetime.datetime.now()
    sql_date = cur_date.strftime("%G") + "-" + cur_date.strftime("%m") + "-" + cur_date.strftime("%d")

    # initialize the db and retrieve the person_id to get their daily nutrient info
    db = get_db()
    row = db.execute('SELECT person_id FROM account_info WHERE username = ?', (session['username'],)).fetchone()
    correct_id = row['person_id']
    daily_data = db.execute('SELECT * FROM daily_nutrient WHERE person_id=? AND day=?',
                                [correct_id, sql_date]).fetchone()
    daily_food = db.execute('SELECT * FROM foods_eaten WHERE person_id=? AND day=?',
                            [correct_id, sql_date]).fetchall()
    if daily_data is None:
        # check if data for the day has been saved, if not set to 0
        generate_graph(0,0,0,0)
        daily_data = {'daily_cals':0,
                      'daily_fats':0,
                      'daily_carbs':0,
                      'daily_protein':0}
    else:
        # create a graph using the retrieved values from the db for this current day
        generate_graph(
            int(daily_data['daily_cals']),
            int(daily_data['daily_fats']),
            int(daily_data['daily_carbs']),
            int(daily_data['daily_protein']),
        )

    # these are passed through to generate the loading bars
    bmr_row = db.execute('SELECT bmr FROM survey_info WHERE person_id = ?', [correct_id]).fetchone()
    user_bmr = int(bmr_row['bmr'])
    needed_protein = int((user_bmr * 0.3) / 4)
    needed_carbs = int((user_bmr * 0.5) / 4)
    needed_fats = int((user_bmr * 0.2) / 9)
    return render_template("progress.html", graph_url="/static/progress_chart.png", user_bmr=user_bmr,
                           needed_protein=needed_protein, needed_fats=needed_fats, needed_carbs=needed_carbs,
                           daily_data=daily_data, daily_food=daily_food)

@app.route('/dislike_food', methods=['POST'])
def dislike_food():
    food = request.form.get("name")


    db = get_db()
    row = db.execute('SELECT person_id FROM account_info WHERE username = ?', (session['username'],)).fetchone()
    correct_id = row['person_id']
    preference = db.execute("SELECT opinion FROM food_preferences WHERE person_id = ? AND food_name = ?",
               (correct_id, food)).fetchone()

    # if the food is already set to dislike, ignore
    if preference and preference['opinion'] == "dislike":
        pass

    # if the food exists in the table but is set to something else, update the opinion to dislike
    elif preference:
        db.execute("UPDATE food_preferences SET opinion = ? WHERE person_id = ? AND food_name = ?",
                   ("dislike", correct_id, food))

    # else add the food as disliked
    else:
        db.execute("INSERT INTO food_preferences (person_id, food_name, opinion) VALUES (?,?,?)",
               (correct_id, food, "dislike"))

    db.commit()

    return redirect(url_for('profile'))

@app.route('/favorite_food', methods=['POST'])
def favorite_food():
    food = request.form.get("name")


    db = get_db()
    row = db.execute('SELECT person_id FROM account_info WHERE username = ?', (session['username'],)).fetchone()
    correct_id = row['person_id']
    print(food)
    preference = db.execute("SELECT opinion FROM food_preferences WHERE person_id = ? AND food_name = ?",
                            (correct_id, food)).fetchone()

    # if the food is already set to dislike, ignore
    if preference and preference['opinion'] == "favorite":
        pass

    # if the food exists in the table but is set to something else, update the opinion to dislike
    elif preference:
        db.execute("UPDATE food_preferences SET opinion = ? WHERE person_id = ? AND food_name = ?",
                   ("favorite", correct_id, food))

    # else add the food as disliked
    else:
        db.execute("INSERT INTO food_preferences (person_id, food_name, opinion) VALUES (?,?,?)",
                   (correct_id, food, "favorite"))

    db.commit()

    return redirect(url_for('profile'))


@app.route('/remove_food', methods=['POST'])
def remove_food():
    '''func: remove_food: allows user to remove a food that they ate that day. Removes the food from db,
    also subtracts the nutritional information from the user's daily info.'''
    # get user specific info for the day to reference correct table values
    cur_date = datetime.datetime.now()
    sql_date = cur_date.strftime("%G") + "-" + cur_date.strftime("%m") + "-" + cur_date.strftime("%d")

    # initialize the db and retrieve the person_id to get their daily nutrient info
    db = get_db()
    row = db.execute('SELECT person_id FROM account_info WHERE username = ?', (session['username'],)).fetchone()
    correct_id = row['person_id']

    # these are from the form that is submitted per food item
    food_name = request.form["food_name"]
    id = request.form['id']

    # select the food from the form that is submitted
    food_to_delete = db.execute('SELECT * FROM foods_eaten WHERE person_id = ? AND day = ? AND food_name = ? AND id = ?',
               [correct_id, sql_date, food_name, id]).fetchone()

    # as long as there is a match, get the active user's daily nutrition
    if food_to_delete is not None:
        daily_data = db.execute('SELECT * FROM daily_nutrient WHERE person_id=? AND day=?',
                                [correct_id, sql_date]).fetchone()

        # once daily nutrition is stored, subtract the food selected's nutritional info from daily total
        if daily_data is not None:
            updated_cals = daily_data['daily_cals'] - food_to_delete['cals']
            updated_carbs = daily_data['daily_carbs'] - food_to_delete['carbs']
            updated_fats = daily_data['daily_fats'] - food_to_delete['fats']
            updated_protein = daily_data['daily_protein'] - food_to_delete['protein']

            # update those new values in the table for the specific user
            db.execute('UPDATE daily_nutrient SET daily_cals = ?, daily_carbs = ?, daily_fats = ?, daily_protein = ? WHERE person_id = ? AND day = ?',
                       [updated_cals, updated_carbs, updated_fats, updated_protein, correct_id, sql_date])

        # after updating, delete the row from the table to ensure it won't display
        db.execute('DELETE FROM foods_eaten WHERE person_id = ? AND day = ? AND food_name = ? AND id = ?',
                                    [correct_id, sql_date, food_name, id])
    db.commit()

    # pass through all the needed variables to render progress
    daily_food = db.execute('SELECT * FROM foods_eaten WHERE person_id=? AND day=?',
                            [correct_id, sql_date]).fetchall()

    bmr_row = db.execute('SELECT bmr FROM survey_info WHERE person_id = ?', [correct_id]).fetchone()
    user_bmr = int(bmr_row['bmr'])
    needed_protein = int((user_bmr * 0.3) / 4)
    needed_carbs = int((user_bmr * 0.5) / 4)
    needed_fats = int((user_bmr * 0.2) / 9)

    # reassign the daily data to the updated version so that the graph can be updated correctly
    daily_data = db.execute('SELECT * FROM daily_nutrient WHERE person_id=? AND day=?',
                            [correct_id, sql_date]).fetchone()

    generate_graph(
        int(daily_data['daily_cals']),
        int(daily_data['daily_fats']),
        int(daily_data['daily_carbs']),
        int(daily_data['daily_protein']),)

    return render_template("progress.html", graph_url="/static/progress_chart.png",
                           daily_data=daily_data, user_bmr=user_bmr, needed_protein=needed_protein,
                           needed_fats=needed_fats, needed_carbs=needed_carbs, daily_food=daily_food)
@app.route('/profile', methods=['GET'])
def profile():
    # displays all the information meant for the profile tab
    # retrieve person_id to get info from all databases
    db = get_db()
    row = db.execute('SELECT person_id FROM account_info WHERE username = ?', (session['username'],)).fetchone()
    correct_id = row['person_id']
    # gets current time on users device in SQL format
    cur_date = datetime.datetime.now()
    sql_date = cur_date.strftime("%G") + "-" + cur_date.strftime("%m") + "-" + cur_date.strftime("%d")

    # https://www.w3schools.com/sql/sql_count.asp for count function
    # "AS count" allows it to have jinja reference of count
    # get all information via person_id from all tables
    my_favorite_food = db.execute('SELECT food_name, COUNT(*) as count FROM foods_eaten WHERE person_id = ? GROUP BY food_name ORDER BY count DESC',
                                   [correct_id]).fetchone()
    today_popular_food = db.execute('SELECT food_name, COUNT(*) as count FROM foods_eaten WHERE day = ? GROUP BY food_name ORDER BY count DESC',
                                   [sql_date]).fetchone()
    all_time_popular_food = db.execute('SELECT food_name, COUNT(*) as count FROM foods_eaten GROUP BY food_name ORDER BY count DESC').fetchone()

    survey_information = db.execute('SELECT * FROM survey_info WHERE person_id=?',
                                    [correct_id]).fetchone()

    favorite_rows = db.execute('SELECT food_name FROM food_preferences WHERE opinion = ? AND person_id = ?', ("favorite", correct_id)).fetchall()
    dislike_rows = db.execute('SELECT food_name FROM food_preferences WHERE opinion = ? AND person_id = ?', ("dislike", correct_id)).fetchall()

    favorites = []
    for row in favorite_rows:
        favorites.append(row['food_name'])

    dislikes = []
    for row in dislike_rows:
        dislikes.append(row['food_name'])
    # Example: pretend these are performance results for the current month
    # print(favorites)
    # print(dislikes)
    # pass all information to profile tab template
    return render_template('profile.html', username=session.get('username'),
                           my_favorite_food=my_favorite_food, today_popular_food=today_popular_food,
                           all_time_popular_food=all_time_popular_food, dislikes=dislikes, favorites=favorites,
                           survey_information=survey_information)
@app.route('/history', methods=['GET'])
def history():
    db = get_db()

    # Get current user info
    username = session.get('username')
    if not username:
        return redirect(url_for('login'))

    user_row = db.execute('SELECT person_id FROM account_info WHERE username = ?', [username]).fetchone()
    if not user_row:
        flash("User not found.")
        return redirect(url_for('login'))
    user_id = user_row['person_id']

    #check BMR is present
    bmr_row = db.execute('SELECT bmr FROM survey_info WHERE person_id = ?', [user_id]).fetchone()
    if not bmr_row:
        flash("Complete your survey to access profile.")
        return redirect(url_for('survey'))

    user_bmr = int(bmr_row['bmr'])
    goal_protein = (user_bmr * 0.3) / 4
    goal_carbs = (user_bmr * 0.5) / 4
    goal_fats = (user_bmr * 0.2) / 9

    #get datetime info
    current_date = date.today()
    current_month = current_date.month
    current_year = current_date.year
    # had to play with this a bit. basically it needs the zero to the left and was being super
    # annoying about it until I found this method
    month_str = str(current_month).zfill(2)

    # all entries for the month
    rows = db.execute('''SELECT day, daily_protein, daily_carbs, daily_fats FROM daily_nutrient 
           WHERE person_id = ? AND day LIKE ?''',[user_id, f"{current_year}-{month_str}-%"]
    ).fetchall()

    #use data to pass in a color for each day
    events = []
    for row in rows:
        day_str = row['day']
        protein = float(row['daily_protein'])
        carbs = float(row['daily_carbs'])
        fats = float(row['daily_fats'])
        #add events to be passed in to FullCalendar events page
        if protein >= goal_protein and carbs >= goal_carbs and fats >= goal_fats:
            events.append({"title": "Macro Goals Met", "start": day_str, "color": "green"})
        else:
            events.append({"title": "Macro Goals Missed", "start": day_str, "color": "red"})
    print(events)
    return render_template('history.html', username=username, events=events)