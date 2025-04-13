# This is a sample Python script.

# Press ⌃F5 to execute it or replace it with your code.
# Press Double ⇧ to search everywhere for classes, files, tool windows, actions, and settings.
from bs4 import BeautifulSoup
import requests
import json
from pathlib import Path
# Load Sodexo Menu HTML
url = 'https://iwu.sodexomyway.com/en-us/locations/bertholf-commons'
page = requests.get(url)
soup = BeautifulSoup(page.text, "html.parser")

# Menu is in a script tag, so find all script tags
script_tags = soup.find_all('script')

# look through the script tags for specific menu item
menu_data = None
for script_tag in script_tags:

    # Find the last instance of the menu tag that the menu has and split after equals sign that follows 'menu'
    if 'menu' in script_tag.text:
        try:
            # here the text is formatted by removing the semicolon at the end, and then turned into a python object
            # with json.loads Source: https://www.analyticsvidhya.com/blog/2024/01/understanding-json-loads-and-json-dump-in-python/#:~:text=Differences%20in%20Functionality-,The%20json.,In%20other%20words%2C%20json.
            json_menu = script_tag.text.strip().split("=")[1].strip(';')
            menu_data = json.loads(json_menu)
            break

        # if the script tag isn't found, don't crash. Just move on
        except (json.JSONDecodeError, ValueError):
            continue


# if the menu is found, format it for a file using .dumps
if menu_data:
    print("Menu found")
    # used to find the structure of the json object for request
    menu_object = json.dumps(menu_data)
    # print(menu_object)

# long indexing through the nested dictionaries and lists of the JSON object to get to the lunch and dinner menus!
sections = menu_data["composition"]["subject"]["regions"][1]["fragments"][0]["content"]["main"]['sections']

#empty list will store the menu items per meal
breakfast = []
lunch = []
dinner = []

# go through each food item object's nested structure
for section in sections:
    for group in section.get('groups'):
        for food in group.get('items'):

            # get meal offered attribute to check when it is available
            meal = food.get("meal").upper()
            # print(food)
            # get important information for app (I can get more if needed)
            food_dict = {
                "name": food.get("formalName"),
                "calories": food.get("calories"),
                "protein": food.get("protein"),
                "carbohydrates": food.get("carbohydrates"),
                "fats": food.get('fat'),
                "Vegetable": food.get('isPlantBased')
            }

            # organize data into 3 lists depending on meal
            if "BREAKFAST" in meal and food_dict['calories'] != "":
                breakfast.append(food_dict)
            elif "LUNCH" in meal and food_dict['calories'] != "":
                lunch.append(food_dict)
            elif "DINNER" in meal and food_dict['calories'] != "":
                dinner.append(food_dict)


def get_breakfast():
    return breakfast
def get_lunch():
    return lunch
def get_dinner():
    return dinner
