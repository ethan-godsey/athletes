from main import get_breakfast, get_lunch, get_dinner
from flask import Flask, request, g, redirect, url_for, render_template, flash, session
from sqlite3 import dbapi2 as sqlite3
import matplotlib.pyplot as plt
import os
import time

app = Flask(__name__)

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




