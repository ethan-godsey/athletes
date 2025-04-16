document.addEventListener('DOMContentLoaded', function() {
    let total_calories = 0;
    let total_protein = 0;
    let total_carbs = 0;
    let total_fats = 0;
    let food_list = []

    function displayMeal() {
        document.getElementById('total_calories').innerHTML = `Total Calories: ${total_calories}`;
        document.getElementById('total_protein').innerHTML = `Total grams Protein: ${total_protein}`;
        document.getElementById('total_carbohydrates').innerHTML = `Total grams Carbs: ${total_carbs}`;
        document.getElementById('total_fats').innerHTML = `Total grams Fats: ${total_fats}`;
    }

    document.querySelectorAll('.create').forEach(foodItem => {
        const numSelected = foodItem.querySelector('.num_selected');

        foodItem.querySelector('.adder').addEventListener('click', () => {
            const name = (foodItem.querySelector('.name').textContent)
            const cals = parseInt(foodItem.querySelector('.calories').innerHTML);
            const fats = parseInt(foodItem.querySelector('.fats').innerHTML);
            const carbs = parseInt(foodItem.querySelector('.carbs').innerHTML);
            const protein = parseInt(foodItem.querySelector('.protein').innerHTML);
            let num_selected = parseInt(numSelected.innerHTML);
            numSelected.innerHTML = num_selected + 1;

            total_calories += cals;
            total_protein += protein;
            total_carbs += carbs;
            total_fats += fats;
            food_list.push(name)

            displayMeal();
        });

        foodItem.querySelector('.deleter').addEventListener('click', () => {
            let num_selected = parseInt(numSelected.innerHTML);
            if (parseInt(foodItem.querySelector('.num_selected').innerHTML) > 0) {
                // https://stackoverflow.com/questions/24427621/innertext-vs-innerhtml-vs-label-vs-text-vs-textcontent-vs-outertext
                const name = (foodItem.querySelector('.name').textContent)
                const cals = parseInt(foodItem.querySelector('.calories').innerHTML);
                const fats = parseInt(foodItem.querySelector('.fats').innerHTML);
                const carbs = parseInt(foodItem.querySelector('.carbs').innerHTML);
                const protein = parseInt(foodItem.querySelector('.protein').innerHTML);

                const index = food_list.indexOf(name);

                // https://www.w3schools.com/jsref/jsref_splice.asp
                if (index !== -1)
                    {
                        food_list.splice(index, 1);
                    }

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

        // function updates form values to be passed to flask application and held in the daily session
        document.getElementById('super_recognizable_form').addEventListener('click', () => {
            console.log("Function initiated");
            const cals = parseInt(document.getElementById('total_calories').innerHTML.split(':')[1]);
            const fats = parseInt(document.getElementById('total_fats').innerHTML.split(':')[1]);
            const carbs = parseInt(document.getElementById('total_carbohydrates').innerHTML.split(':')[1]);
            const protein = parseInt(document.getElementById('total_protein').innerHTML.split(':')[1]);
            console.log(cals);
            console.log(protein);
            console.log(fats);
            console.log(carbs);
            // set values parsed from calculator strings to raw integers
            document.getElementById('foods_selected').value = JSON.stringify(food_list);
            document.getElementById('h_cals').value = cals;
            document.getElementById('h_fats').value = fats;
            document.getElementById('h_carbs').value = carbs;
            document.getElementById('h_protein').value = protein;
        });
});

