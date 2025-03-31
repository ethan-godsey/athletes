# Iteration Report 1t: Athl-Eats Application Development
### Team: Athl-Eats
### Iteration Dates: March 22 - March 29, 2025
### Report Date: March 31, 2025
## Team Members
* Keira - Back End Developer (Focus on Data Storage and User Security)
* Jack - Front End Data Collection and Display
* Ethan - Data Analytics (Focus on Data Scraping and Display)
## Iteration Goal
#### - Access university food data, and users logged in with their own diet plan based on a survey they take after creating an account. This includes a basic UI and scraping data from the university website.
## Work Completed
- Data Scraping
- Menu Display
- App framework, including databases
- Login and registration page
### Tasks:
* Designed LogIn and subsequent surveying for users
* Set up a SQLite database with  “User-Info” and “Survey-Info" tables (User columns: id, username, password, email) (Survey columns: id, bmr)
### Status: Fully functional
### Hours Spent: 2 hours
- Survey and Data Collection(Jack)
### Tasks:
* Utilize HTML to create basic survey to gather user info 
  * Use information and calculation to create a BMR for each user 
  * Store BMR 
  * Begin implementation of a graph to display progress
### Status: Completed, with minor bugs regarding displaying data.
### Hours Spent: 8 hours
- User login/ Database initialization (Keira)
### Tasks:
* Create a secure user login page for Athl-Eats.
* Create registration page for new users who want to sign up.
* Create session’s for each specific user.
* Store user information into a database, link each database through id.
* Create unit tests for login, registration, and logging out.
### Status: Mostly done, with unit tests still needing to be implemented. Databases and user login created and working. Little bootstrap to make the page login look nice.
#### Hours Spent: 8 hours
- Data Gathering/UI (Ethan)
### Tasks:
* Integrate university food data to UI friendly selectables 
  * Scrape data from University website and organize into structure
* Implement a create a meal tab for users 
  * Allow users to add their own meals to a day’s plan
 * Create user tests for incoming functionality to follow TDD protocols
### Status: Done with Data scraping, still need to link database to create tab, and also improve UI in both the home and create a meal tab. Need to implement unit tests.
### Hours Spent: 15 hours
## Key Metrics
#### Total Hours 
- Worked 33 hours
#### Tasks Planned
- 4
#### Tasks Completed
- 4
#### Completion Rate
- 100%
### Bugs Identified
1 pending - Survey Data Collection


## Challenges
- Dependencies were not accounted for well, but early in the iteration we caught and changed our mistake
## Next Steps
- Resolve Remaining Bug: Jack to fix survey not returning BMR (estimated 1 hour).
- Secure Login: Have Google not recognize logging in as a security breach. Keira to assess the issue.
## Team Feedback
* Ethan: “Once we connect the pieces we've built the app will be mostly done, and more ambitious tasks can be tried. We're in a great spot”
* Jack: “Very promising first iteration. Lots of productive work and foundation set”
* Keira: “Lots of work completed in a rather short amount of time. Great outlook for the rest of the project with room to be ambitious. Hope to have a functional app for the specific login.”

## Plan for iteration 2:
- Implement Meal Suggestions
- Implement Favorites/Disliked 
- Implement Daily Progress Page/Calorie Tracking
