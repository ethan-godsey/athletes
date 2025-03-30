document.addEventListener('DOMContentLoaded', function() {
    let total_calories = 0;
    let total_protein = 0;
    let total_carbs = 0;
    let total_fats = 0;


    function displayMeal() {
        document.getElementById('total_calories').innerHTML = `Total Calories: ${total_calories}`;
        document.getElementById('total_protein').innerHTML = `Total Protein: ${total_protein}g`;
        document.getElementById('total_carbohydrates').innerHTML = `Total Carbs: ${total_carbs}g`;
        document.getElementById('total_fats').innerHTML = `Total Fats ${total_fats}g`;
    }

    document.querySelectorAll('.create').forEach(foodItem => {
        const numSelected = foodItem.querySelector('.num_selected');

        foodItem.querySelector('.adder').addEventListener('click', () => {
            const cals = parseInt(foodItem.querySelector('.calories').innerHTML);
            const fats = parseInt(foodItem.querySelector('.fats').innerHTML);
            const carbs = parseInt(foodItem.querySelector('.carbs').innerHTML);
            const protein = parseInt(foodItem.querySelector('.protein').innerHTML);
            let num_selected = parseInt(numSelected.innerHTML);
            num_selected += 1;
            numSelected.innerHTML = num_selected;

            total_calories += cals;
            total_protein += protein;
            total_carbs += carbs;
            total_fats += fats;

            displayMeal();
        });

        foodItem.querySelector('.deleter').addEventListener('click', () => {
            let num_selected = parseInt(numSelected.innerHTML);
            if (parseInt(foodItem.querySelector('.num_selected').innerHTML) > 0) {
                const cals = parseInt(foodItem.querySelector('.calories').innerHTML);
                const fats = parseInt(foodItem.querySelector('.fats').innerHTML);
                const carbs = parseInt(foodItem.querySelector('.carbs').innerHTML);
                const protein = parseInt(foodItem.querySelector('.protein').innerHTML);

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
    document.addEventListener('DOMContentLoaded', () => {
        document.querySelector('.add_meal').addEventListener('click', () => {
            const cals = parseInt(document.querySelector('#total_calories').innerHTML);
            const fats = parseInt(document.querySelector('#total_fats').innerHTML);
            const carbs = parseInt(document.querySelector('#total_carbohydrates').innerHTML);
            const protein = parseInt(document.querySelector('#total_proteins').innerHTML);
            console.log(cals);
            console.log(protein);
            console.log(fats);
            console.log(carbs);
            // set values parsed from calculator strings to raw integers
            document.getElementById('h_cals').value = cals;
            document.getElementById('h_fats').value = fats;
            document.getElementById('h_carbs').value = carbs;
            document.getElementById('h_protein').value = protein;

        });
    });
});

