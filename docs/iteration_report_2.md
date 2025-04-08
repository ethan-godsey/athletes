# Iteration Report 2: Athl-Eats Application Development
### Team: Athl-Eats
### Iteration Dates: March 30- April 6, 2025
### Report Date: April 7, 2025
## Team Members
* Keira - Back End Developer (Focus on Data Storage and User Security)
* Jack - Front End Data Collection and Display
* Ethan - Data Analytics (Focus on Data Scraping and Display)
## Iteration Goal
### Utilize Databases to store and display user information, account features like login/logout finalized, create basic meal suggestion algorithm, update progress page
## Work Completed
* Progress Page
* Profile Bootstrap
* Databases for login fully functional
* Logout/registration
* Meal algorithm
### Tasks:
* Designed LogIn and subsequent surveying for users
* Set up a SQLite database with  “User-Info” and “Survey-Info" tables (User columns: id, username, password, email) (Survey columns: id, bmr)
### Status: Fully functional
### Hours Spent: 2 hours
- Data Display (Jack)
### Tasks:
* Use Matplotlib to create a progress graph
**Use information from session to have user-specific caloric data
**Save and display PNG file
**Started working on macronutrient-specific graphs
### Status: Completed and functional.
### Hours Spent: 4 hours
- Unit Tests/ History Profile Tab (Keira)
### Tasks:
* Create a unit tests class for all the login and register functions
* Create profile html to store the history option
* Using bootstrap, customize the profile tab to build a general layout 
* Account deletion button
### Status: Unit tests for login features and bootstrap for profile tab is completed, with the bootstrap subject to change. The ability to check your history and account deletion is still a work in progress.
### Hours Spent: 4 hours
- Data Gathering/UI (Ethan)
### Tasks:
* Use gathered food data of the day to make preselected meals
** create an algorithm within the scope of the user’s parameters
* Link session data and stored table data for progress tab and algorithm
### Status: Algorithm of food creation works, but is very finicky. It is akin to a “slot machine” and could use some improvements. Also it is not tested yet, so that is a major priority in regards to the week’s work. As for the session data, it is linked. We need to make sure the username is linked to only its data though. Also we want the session to reset every 24 hours.
### Hours Spent: 9 hours
## Key Metrics
- Total worked:       19 hours
- Tasks planned:        4
- Tasks complete:    3
- Completion rate:   75%



## Bugs identified
Data is the same for each new account registered and logged in
The progress bar cannot be reset as of current state
## Challenges
Implementing a calendar is seen as a big hurdle to overcome
Creating an algorithm that is actually very thought out will be difficult too. The balance between being specific with parameters and getting meals premade
## Next Steps
- Resolve Remaining Bug: Switch calorie data from session variables to databases. Add ability to clear data on the progress bar for each new day.
- History and Account Deletion: Add the ability to delete accounts and the option to look at past meals. Keira is to work on this task.
- Unit Tests: Add unit testing for basically everything. All members will likely help with this
- Meal Algorithm: Update meal algorithm to avoid “slot machine”. Ethan will work on this.
## Team Feedback
* Ethan: “Weaker week of work as far as hours put in. However, the functionality of the app is almost complete, and we can work on more stylistic things soon. Overall I think we all have a solid understanding of the architecture of the app and where it will go from here.”
* Jack: “We completed the majority of our project’s foundation, and have plenty of time to tackle some of the more daunting tasks”
* Keira: “Our main functionality is completed for the project, this gives us more opportunities to work on bigger and more ambitious aspects of the project, like the algorithm for auto generated meal plans, the ability to see more than just the Bertholf Commons for food, and a month's worth of meal history.”

