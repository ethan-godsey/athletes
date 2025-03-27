from main import get_breakfast, get_lunch, get_dinner
from flask import Flask, request, g, redirect, url_for, render_template, flash
from sqlite3 import dbapi2 as sqlite3
import os

app = Flask(__name__)
@app.route('/')
def breakfast_concept():
    breakfast = get_breakfast()
    lunch = get_lunch()
    dinner = get_dinner()
    return render_template('home.html', lunch=lunch, dinner=dinner)

def get_BMR(height: int, weight: int, age: int, activity: int, gender: int) -> int:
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
    #Should eventually be stored into a database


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
            bmr = get_BMR(height, weight, age, activity, gender)
        except ValueError:
            bmr = "Invalid input"
    return render_template('survey.html', bmr=bmr)

if __name__ == '__main__':
    app.run()

@app.route('/create')
def create_meal():
    return(render_template('home.html'))


