document.addEventListener('DOMContentLoaded', () => {
    const heightInput = document.getElementById('height');
    const weightInput = document.getElementById('weight');
    const bmiDisplay = document.getElementById('bmi-calc-container');

    const updateBMI = () => {
        const height = parseFloat(heightInput.value);
        const weight = parseFloat(weightInput.value);

        if (!isNaN(height) && !isNaN(weight) && height > 0 && weight > 0) {
            const bmi = weight / ((height / 100) ** 2);
            let category = '';
            let badgeClass = '';

            if (bmi < 18.5) {
                category = 'Underweight';
                badgeClass = 'bmi-normal';
            } else if (bmi < 25.0) {
                category = 'Normal Weight';
                badgeClass = 'bmi-normal';
            } else if (bmi < 30.0) {
                category = 'Overweight';
                badgeClass = 'bmi-overweight';
            } else {
                category = 'Clinically Obese';
                badgeClass = 'bmi-obese';
            }

            bmiDisplay.innerHTML = `
                <div class="bmi-calc-display">
                    <div class="bmi-metric-text">
                        <span>Calculated Patient BMI:</span>
                        <strong>${bmi.toFixed(2)}</strong> kg/m²
                    </div>
                    <span class="bmi-badge ${badgeClass}">${category}</span>
                </div>
            `;
            bmiDisplay.style.display = 'block';
        } else {
            bmiDisplay.style.display = 'none';
        }
    };

    if (heightInput && weightInput && bmiDisplay) {
        heightInput.addEventListener('input', updateBMI);
        weightInput.addEventListener('input', updateBMI);
    }
});
