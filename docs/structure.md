# Structure
## Views
### Nav bar glued to the top
- On every page, and will hold the links to the other views
- Includes links to homepage, create page, profile page, and progress page (more below)
- Will display where user is at in the app at the current time
### Homepage
- Shows all suggested meals that are availible now and later in the day
- Each meal will be a clickable button to view more and add to the daily tracker
### Meal (clicked)
- User will be brought to a screen with a constructed meal
- Components of the meal will be displayed with a minus button to take some away.
- Plus button will be on the meal card to add meal to daily progress
- Thumbs up or down can indicate whether to reccomend or not reccomend the meal more
### Create Page
- Left side of the page will contain availible meal items for the day to select as buttons
- Right side will be a calculator, tabulating the selected values of picked items
- Submit button will be on bottom of calculator to enter a meal towards daily progress
### Profile Page
- Dietary restrictions and caloric needs can be updated here
- Food log history can be tracked here with a calendar view
### Progress Page
- A page dedicated to the daily progress towards diet goals
- There will be loading bars corresponding to the macronutrients and calories achieved that day
- A simple summary of the day's have's and have nots
  
## Database Schema
### Food table
#### Columns
- Food availible that day by name
- Location
- Nutritional information
### User table
#### Columns
- Username
- Hashed password
- Dietary goals per day (amounts to eat)
- Favorite food (linked to name of food in Food Table)
- Diet history
  
## User Interactions
- Add meal
  1. Adds to daily progress
  2. Shows "added meal" message
- Dislike meal
  1. Possible animation while meal disappears
  2. Flashes "meal deleted" message
- Like meal
  1. Represented by a gold star
  2. Adds consideration to reccomendation
- Change tabs
  1. Quick fluid motion to change views
  2. Any unsubmitted forms clear
- Log In/Log Out
  1. Loading twirl while user waits
  2. "Successful log (in/out)" message flashes accordingly
