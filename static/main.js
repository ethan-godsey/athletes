document.addEventListener('DOMContentLoaded', function() {
    // get constants of tallys for nutrients
    let total_calories = 0;
    let total_protein = 0;
    let total_carbs = 0;
    let total_fats = 0;

    // accrue a list of the names to put in table after
    let food_list = []

    function displayMeal() {
        // displays all of the information client-side in calculator
        document.getElementById('total_calories').innerHTML = `Total Calories: ${total_calories}`;
        document.getElementById('total_protein').innerHTML = `Total grams Protein: ${total_protein}`;
        document.getElementById('total_carbohydrates').innerHTML = `Total grams Carbs: ${total_carbs}`;
        document.getElementById('total_fats').innerHTML = `Total grams Fats: ${total_fats}`;
    }

    document.querySelectorAll('.create').forEach(foodItem => {
        // keep track of how many times an item is added to the meal
        const numSelected = foodItem.querySelector('.num_selected')

        // when the add button is clicked, get the food's info from the form
        foodItem.querySelector('.adder').addEventListener('click', () => {
            const name = (foodItem.querySelector('.name').textContent)
            const cals = parseInt(foodItem.querySelector('.calories').innerHTML);
            const fats = parseInt(foodItem.querySelector('.fats').innerHTML);
            const carbs = parseInt(foodItem.querySelector('.carbs').innerHTML);
            const protein = parseInt(foodItem.querySelector('.protein').innerHTML);
            let num_selected = parseInt(numSelected.innerHTML);

            // update the amount added to the meal, and update total nutrients on calculator
            numSelected.innerHTML = num_selected + 1;
            total_calories += cals;
            total_protein += protein;
            total_carbs += carbs;
            total_fats += fats;
            food_list.push(name)

            // update the display
            displayMeal();
        });

        // opposite of the adder: runs when red delete button is clicked
        foodItem.querySelector('.deleter').addEventListener('click', () => {
            let num_selected = parseInt(numSelected.innerHTML);
            // only allow for deletion is there has already been a food added
            if (parseInt(foodItem.querySelector('.num_selected').innerHTML) > 0) {
                // https://stackoverflow.com/questions/24427621/innertext-vs-innerhtml-vs-label-vs-text-vs-textcontent-vs-outertext
                // this text content unwraps the food name from the strong tags it is in
                const name = (foodItem.querySelector('.name').textContent)
                const cals = parseInt(foodItem.querySelector('.calories').innerHTML);
                const fats = parseInt(foodItem.querySelector('.fats').innerHTML);
                const carbs = parseInt(foodItem.querySelector('.carbs').innerHTML);
                const protein = parseInt(foodItem.querySelector('.protein').innerHTML);

                // get the name out of the js list by getting index
                const index = food_list.indexOf(name);

                // https://www.w3schools.com/jsref/jsref_splice.asp
                // if the name exists in the list, delete the index
                if (index !== -1)
                    {
                        food_list.splice(index, 1);
                    }

                // update how many are selected and nutritional data before displaying new data
                num_selected -= 1;
                numSelected.innerHTML = num_selected;

                total_calories -= cals;
                total_protein -= protein;
                total_carbs -= carbs;
                total_fats -= fats;

                displayMeal();
            }
        });
    });
    // to implement this search bar, i referred to notes from CS50 lecture with javascript as well
    // as this tutorial on YouTube https://www.youtube.com/watch?v=sT6TCWt1YP8
    // get the food-search input in the search bar every time a keystroke comes in
    const searchQuery = document.getElementById('food-search');
        if (searchQuery)
        {
            searchQuery.addEventListener("keyup", () =>{

                // make the input lowercase for case insensitivity
                const foodQuery = searchQuery.value.toLowerCase()
                const foodItems = document.querySelectorAll('.create')

                // get each food item's food-name and check if the query is in it
                foodItems.forEach((item) => {
                const foodText = item.textContent.toLowerCase();

                // if it is, display it
                if (foodText.includes(foodQuery)){
                    item.style.display = '';
                }

                // otherwise set the style to none display
                else {
                    item.style.display = 'none';
                }
            });
            });
        }

        // function updates form values to be passed to flask application and held in the daily session
        document.getElementById('super_recognizable_form').addEventListener('click', () => {
            // for testing; this wasn't working for a while
            console.log("Function initiated");
            // when the add meal is hit, update the form values to the values from the calculator
            const cals = parseInt(document.getElementById('total_calories').innerHTML.split(':')[1]);
            const fats = parseInt(document.getElementById('total_fats').innerHTML.split(':')[1]);
            const carbs = parseInt(document.getElementById('total_carbohydrates').innerHTML.split(':')[1]);
            const protein = parseInt(document.getElementById('total_protein').innerHTML.split(':')[1]);

            // also testing through client side inspector
            console.log(cals);
            console.log(protein);
            console.log(fats);
            console.log(carbs);

            // set values parsed from calculator strings to raw integers and a string to be passed
            document.getElementById('foods_selected').value = JSON.stringify(food_list);
            document.getElementById('h_cals').value = cals;
            document.getElementById('h_fats').value = fats;
            document.getElementById('h_carbs').value = carbs;
            document.getElementById('h_protein').value = protein;
        });
});

