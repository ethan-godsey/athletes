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
        foodItem.querySelector('.adder').addEventListener('click', () => {
            const cals = parseInt(foodItem.querySelector('.calories').innerHTML);
            const fats = parseInt(foodItem.querySelector('.fats').innerHTML);
            const carbs = parseInt(foodItem.querySelector('.carbs').innerHTML);
            const protein = parseInt(foodItem.querySelector('.protein').innerHTML);

            total_calories += cals;
            total_protein += protein;
            total_carbs += carbs;
            total_fats += fats;

            displayMeal();
        });

        foodItem.querySelector('.deleter').addEventListener('click', () => {
            const cals = parseInt(foodItem.querySelector('.calories').innerHTML);
            const fats = parseInt(foodItem.querySelector('.fats').innerHTML);
            const carbs = parseInt(foodItem.querySelector('.carbs').innerHTML);
            const protein = parseInt(foodItem.querySelector('.protein').innerHTML);

            total_calories -= cals;
            total_protein -= protein;
            total_carbs -= carbs;
            total_fats -= fats;

            displayMeal();
        });
    });
});

