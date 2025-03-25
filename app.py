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
    return render_template('home.html', breakfast=breakfast, lunch=lunch, dinner=dinner)

@app.route('/create')
def create_meal():
    return(render_template('home.html'))


