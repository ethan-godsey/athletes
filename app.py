from main import get_breakfast, get_lunch, get_dinner
from flask import Flask, request, g, redirect, url_for, render_template, flash
from sqlite3 import dbapi2 as sqlite3
import os
import time

app = Flask(__name__)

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




