# User Stories for Athl-Eats 

## Priority and Estimation System

We are using a priority scale where 1 is the highest priority and 3 is the lowest. Estimates are measured in points, with higher numbers indicating greater complexity or effort.

### Secure Login

As a user, I want a login so that I can keep my profile private.

- Priority: 1

- Estimate: 1

- Confirmation:

  1. Ensure user data is stored securely behind a username and password.

  2. Prompt users to sign in or create an account.
  3. If "create an account" is selected, prompt for a username and email.

  4. Require a password and password confirmation with at least one special character and number.

  5. Send an email confirmation to verify the email address.

  6. Ensure the account is created only after successful email confirmation.

### Meal Customization for Athletes

As an athlete, I want the meals to fit my specific caloric and nutritional needs.

- Priority: 1

- Estimate: 1

- Confirmation:

  1. Conduct a user survey to gather dietary preferences. 
  2. Collect user’s dietary restrictions. 
  3. Gather height and weight data to tailor meal recommendations. 
  4. Factor in user activity levels. 
  5. Include allergies in meal planning.

### On-Campus Meal Suggestions

As a student, I want recommended meals to be on campus so that I don’t need to travel.

- Priority: 1

- Estimate: 3

- Confirmation:

  1. Scrape food information only from the school's dining menus and restaurants. 
  2. Ensure the data is sourced exclusively from the Sodexo website.

### Automated Meal Recommendations

As a student-athlete, I want meals to be suggested to me to save time.

- Priority: 1

- Estimate: 3

- Confirmation:

  1. Develop an algorithm to match meals with the correct macronutrients and calorie intake. 
  2. Ensure the algorithm stops suggesting meals once macro and calorie targets are met. 
  3. Prevent repetition of food items in the same meal. 
  4. Ensure suggested foods come from the same campus location.

### Food Preferences

As a user, I want to specify foods I like and dislike so that I get tailored meals.

- Priority: 2

- Estimate: 2

- Confirmation:

  1. Include a section in user creation for food preferences.
  2. Implement a feature to "favorite" or "dislike" foods. 
  3. Recommend favorited foods more often. 
  4. Remove disliked foods from suggestions.

### Custom Meal Creation

As a user, I want to be able to create my own meals based on what is available that day.

- Priority: 2

- Estimate: 2

- Confirmation:

  1. Allow users to select food items from the current day’s menu. 
  2. Enable users to specify portion sizes. 
  3. Compile selected foods into a meal.

### Nutritional Progress Tracking

As an athlete, I want to be able to track my daily progress so that I can know what types of foods to focus on in later meals.

- Priority: 2

- Estimate: 2

- Confirmation:

  1. Display a progress bar showing the percentage of daily macronutrient and calorie goals reached. 
  2. Define completion ranges (e.g., 80% completion for carbohydrates may be considered "complete").

### Dining Hours Visibility

As a student, I want to know when food places are open or closed so that I don’t waste time walking to a location.

- Priority: 3

- Estimate: 1

- Confirmation:

  1. Scrape operating hours from the internet. 
  2. Display hours of operation for each food location.

### Dining Notifications

As a user, I want to be notified when places open so that I can get food before it runs out.

- Priority: 3

- Estimate: 2

- Confirmation:

  1. Scrape hours of operation from online sources. 
  2. Send banner notifications when a location opens. 
  3. Send additional notifications for closure events.

### Wait Time Tracking

As an athlete, I want to be able to see wait times for the places I am going to save time.

- Priority: 3

- Estimate: 3

- Confirmation:

  1. Implement geotracking for queue estimation. 
  2. Display estimated wait times for dining locations.

### Campus Events & Deals

As a student, I want to see what events and deals are around campus so that I can adjust my diet accordingly.

- Priority: 3

- Estimate: 3

- Confirmation:

  1. Display food-related campus events (e.g., PB&J night). 
  2. List food deals for the current day. 
  3. Provide nutrition facts for event-specific food items. 
  4. Encourage participation in campus events. 
  5. Include an "Events" tab for easy navigation. 
  6. Allow users to click events for more details. 
  7. Provide a reminder notification feature for upcoming events.

### Eating Habit History

As an athlete, I want to see the history of my eating habits to ensure I am staying consistent with my plan.

- Priority: 3

- Estimate: 3

- Confirmation:

  1. Implement a calendar to log meal history. 
  2. Color-code days based on whether macro goals were met. 
  3. Provide a "History" section where users can review past meals.