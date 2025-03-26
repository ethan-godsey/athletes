from main import get_breakfast, get_lunch, get_dinner
from flask import Flask, request, g, redirect, url_for, render_template, flash
from sqlite3 import dbapi2 as sqlite3
import os

app = Flask(__name__)

BREAKFAST = get_breakfast()
LUNCH = get_lunch()
DINNER = get_dinner()
@app.route('/')

def menu_concept():
    return render_template('home.html', breakfast=BREAKFAST, lunch=LUNCH, dinner=DINNER)

@app.route('/create')
def create_meal():
    return(render_template('home.html'))

def get_time():
    time = 0
    return time

def display_items():
    if get_time() > 5:
        return render_template('create.html', dinner=DINNER)
    elif get_time() < 1 and get_time() > 11:
        return render_template("create.html", lunch=LUNCH)
    elif get_time() < 9:
        return render_template('create.html', breakfast=BREAKFAST)



