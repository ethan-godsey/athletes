# Iteration Report 4: Athl-Eats Application Development
### Team: Athl-Eats
### Iteration Dates: April 13 - April 20, 2025
### Report Date: April 21, 2025
## Team Members
* Keira - Back End Developer (Focus on Data Storage)
* Jack - Front End Data Collection and Display
* Ethan - Data Analytics (Focus on Data Scraping and Display)
## Iteration Goal
### Make sure core functionality is consistent across each user with minimal bugs and accurate information.
## Work Completed
History page with fully functional, interactive calendar
Unit Testing
Profile page updated with account deletion
Bootstrap
### Tasks:
- History and Calendar(Jack)
### Tasks:
* Switch from janky CSS/HTML calendar to FullCalendar implementation
**Pulls from database to mark whether goals were hit or not
### Status: Completed and functional
### Hours Spent: 6 hours

### Tasks:
- Account deletion and bootstrap (Keira)
### Tasks:
* Add the ability to delete an account, via the users password as verification
* Added bootstrap to login and register (only for computers so far)
* Fixed some database bugs (survey and no meals added)
### Status: Completed everything, with only a slight bit of editing to the bootstrap to make it phone friendly. Still need to push the last database fix.
### Hours Spent: 8 hours

### Tasks (Ethan):
* Worked on remove a food functionality from create and home route
** Created table that stores logged foods across the app
* Used SQL to show fun facts about food log data
* Created client side search bar to easily find foods in the create menu
* Added bootstrap to the home page and create page
### Status: Lots of work done this week. The main functionality is sound, and I think the app is becoming something I would use. That being said, this final week will be a lot of work too. The final sprint will be hard but rewarding, and we’ve come a long way already.
### Hours Spent: 20 hours

## Key Metrics
Metric                  Value
Total worked       34 hours
Tasks planned      3
Tasks complete    3
Completion rate   100%


## Bugs identified
If a user navigates back to homepage while in the middle of the survey, it will crash. Can also resubmit survey info multiple times.
## Challenges
Switching all of our old functionality to databases for easier management
Figuring out how much data we need to store in tables based on functionality goals
FullCalendar
## Next Steps
- Fix Bug
- Add more unit tests: Make tests to try out new features
- Make it look better for phone users
- Add final favorite food feature 
- Add option to retake survey on profile page and display the users survey information there as well.
## Team Feedback
* Ethan: “Not super excited about the final sprint, but we will remain optimistic since we’ve come this far already. I am proud to have an app that I can show people, usually they are genuinely surprised we can make something like this.”
* Jack: “Stretch goal could be tough, looking forward to bringing it all together.”
* Keira: “Stretch goal might not be super unique as we've already added features that could have been our goal, but i'm looking forward to what we can do with it.”


