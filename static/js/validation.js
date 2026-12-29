document.addEventListener('DOMContentLoaded', () => {
    const loginForm = document.getElementById('doctor-login-form');
    if (loginForm) {
        const usernameInput = document.getElementById('username');
        const passwordInput = document.getElementById('password');

        const validateField = (input, minLength, errorMsg) => {
            const container = input.closest('.form-group');
            let feedback = container.querySelector('.invalid-feedback');
            
            if (!feedback) {
                feedback = document.createElement('div');
                feedback.className = 'invalid-feedback';
                container.appendChild(feedback);
            }

            if (input.value.trim().length < minLength) {
                input.classList.add('is-invalid');
                feedback.textContent = errorMsg;
                return false;
            } else {
                input.classList.remove('is-invalid');
                return true;
            }
        };

        usernameInput.addEventListener('input', () => validateField(usernameInput, 3, 'Doctor Username must be at least 3 characters.'));
        passwordInput.addEventListener('input', () => validateField(passwordInput, 6, 'Password must be at least 6 characters.'));

        loginForm.addEventListener('submit', (e) => {
            const isUserValid = validateField(usernameInput, 3, 'Doctor Username must be at least 3 characters.');
            const isPassValid = validateField(passwordInput, 6, 'Password must be at least 6 characters.');
            
            if (!isUserValid || !isPassValid) {
                e.preventDefault();
                showNotification('Please correct validation errors before submitting.', 'danger');
            }
        });
    }

    const patientForm = document.getElementById('patient-reg-form');
    if (patientForm) {
        const fields = {
            name: {
                el: document.getElementById('name'),
                validate: (val) => val.trim().length >= 2 && /^[a-zA-Z\s.-]+$/.test(val.trim()),
                msg: 'Please enter a valid patient name (letters/spaces only, min 2 chars).'
            },
            age: {
                el: document.getElementById('age'),
                validate: (val) => {
                    const num = parseInt(val);
                    return !isNaN(num) && num >= 1 && num <= 120;
                },
                msg: 'Age must be a valid integer between 1 and 120.'
            },
            height: {
                el: document.getElementById('height'),
                validate: (val) => {
                    const num = parseFloat(val);
                    return !isNaN(num) && num >= 50 && num <= 250;
                },
                msg: 'Height must be between 50 and 250 cm.'
            },
            weight: {
                el: document.getElementById('weight'),
                validate: (val) => {
                    const num = parseFloat(val);
                    return !isNaN(num) && num >= 10 && num <= 250;
                },
                msg: 'Weight must be between 10 and 250 kg.'
            },
            systolic_bp: {
                el: document.getElementById('systolic_bp'),
                validate: (val) => {
                    const num = parseFloat(val);
                    return !isNaN(num) && num >= 50 && num <= 250;
                },
                msg: 'Systolic BP (ap_hi) must be between 50 and 250 mmHg.'
            },
            diastolic_bp: {
                el: document.getElementById('diastolic_bp'),
                validate: (val) => {
                    const num = parseFloat(val);
                    return !isNaN(num) && num >= 30 && num <= 150;
                },
                msg: 'Diastolic BP (ap_lo) must be between 30 and 150 mmHg.'
            },
            heart_rate: {
                el: document.getElementById('heart_rate'),
                validate: (val) => {
                    const num = parseFloat(val);
                    return !isNaN(num) && num >= 30 && num <= 200;
                },
                msg: 'Heart rate must be between 30 and 200 bpm.'
            }
        };

        const validatePatientField = (fieldKey) => {
            const field = fields[fieldKey];
            const input = field.el;
            const container = input.closest('.form-group') || input.parentElement;
            let feedback = container.querySelector('.invalid-feedback');
            
            if (!feedback) {
                feedback = document.createElement('div');
                feedback.className = 'invalid-feedback';
                container.appendChild(feedback);
            }

            if (!field.validate(input.value)) {
                input.classList.add('is-invalid');
                feedback.textContent = field.msg;
                return false;
            } else {
                input.classList.remove('is-invalid');
                return true;
            }
        };

        Object.keys(fields).forEach(key => {
            fields[key].el.addEventListener('input', () => validatePatientField(key));
            fields[key].el.addEventListener('blur', () => validatePatientField(key));
        });

        patientForm.addEventListener('submit', (e) => {
            let formIsValid = true;
            
            Object.keys(fields).forEach(key => {
                const isValid = validatePatientField(key);
                if (!isValid) formIsValid = false;
            });

            const sys = parseFloat(fields.systolic_bp.el.value);
            const dia = parseFloat(fields.diastolic_bp.el.value);
            if (!isNaN(sys) && !isNaN(dia) && dia >= sys) {
                formIsValid = false;
                fields.diastolic_bp.el.classList.add('is-invalid');
                let feedback = fields.diastolic_bp.el.parentElement.querySelector('.invalid-feedback');
                if (feedback) {
                    feedback.textContent = 'Diastolic BP must be lower than Systolic BP.';
                }
            }

            if (!formIsValid) {
                e.preventDefault();
                showNotification('Form contains invalid patient measurements. Please correct before submitting.', 'danger');
            }
        });
    }
});
