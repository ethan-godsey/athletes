# Iteration Report 3: Athl-Eats Application Development
### Team: Athl-Eats
### Iteration Dates: April 6 - April 13, 2025
### Report Date: April 14, 2025
## Team Members
* Keira - Back End Developer (Focus on Data Storage)
* Jack - Front End Data Collection and Display
* Ethan - Data Analytics (Focus on Data Scraping and Display)
## Iteration Goal
### Make sure core functionality is consistent across each user with minimal bugs and accurate information.
## Work Completed
History page with nearly functional calendar
Switched most data to be stored in DB rather than session
Reset Session daily
Update algorithm for reasonable suggestions with meals
### Tasks:
- History and Calendar(Jack)
### Tasks:
* Use HTML and CSS to make a basic calendar
**Will later take info from DB to display whether goals were hit
### Status: In progress, has some bugs and missing functionality.
### Hours Spent: 5 hours
- Database storage and data management (Keira)
### Tasks:
* Switch all current data storage to databases instead of session variables
* Create a new table that stores the total amount of daily nutrients
* Insert/ update whenever food information is inputted
* Retrieve data for the graph so that it may reset everyday at 12 according to the device's timezone.
### Status: Done, with one push still needed to go through to fix a bug when no meals have been added yet. Also still contains one bug, which is pretty hard to get, but if a developer re-initializes the database while on the homepage, the server will crash since session wont reset along with the databases i assume.
### Hours Spent: 6 hours
- Meal making Algorithm (Ethan)
### Tasks:
* Organize data into lists based on the content of their macronutrients
** Allows for more accurate meal planning than slot machine approach
* Implement a filter tab for meals with more of any macro
** Specifies macro for a user to focus on in their meal
** Added feature that each meal on Athl-Eats has at least 2 vegetables
### Status: Done with algorithm. Now working on tests and profile page. Ideally a user could see what they eat the most.
### Hours Spent: 9 hours
## Key Metrics
Metric                  Value
Total worked       22 hours
Tasks planned      4
Tasks complete    3
Completion rate   75%


## Bugs identified
If a developer re-initializes the database while on the homepage, the server will crash, giving an error
## Challenges
Switching all of our old functionality to databases for easier management
Figuring out how much data we need to store in tables based on functionality goals
## Next Steps
- Finish Calendar Functionality: Fix the calendar so that it takes info from DB as well as not hard coding April in.
- Fix Bug
- Add more unit tests: Make tests to try out new features
- Make the app look aesthetically pleasing:  Work on some CSS and bootstrap
## Team Feedback
* Ethan: “Hammering out some of our more niche features this week, I think we’re in a good spot”
* Jack: “Not much left to do apart from make it pretty. Overall content with how the project trajectory is looking.”
* Keira: “Progress is good. Only a couple of small features left and then its only fixing bugs and working on bootstrap.”
