import os
import sqlite3
import joblib
import numpy as np
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'presurgical_ai_secure_secret_key_ieee_2026'

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message_category = 'warning'

DATABASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'database.db')

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                name TEXT NOT NULL
            )
        ''')
        conn.execute('''
            CREATE TABLE IF NOT EXISTS patients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                age INTEGER NOT NULL,
                gender TEXT NOT NULL,
                height REAL NOT NULL,
                weight REAL NOT NULL,
                systolic_bp REAL NOT NULL,
                diastolic_bp REAL NOT NULL,
                cholesterol INTEGER NOT NULL,
                glucose INTEGER NOT NULL,
                heart_rate REAL NOT NULL,
                smoking INTEGER NOT NULL,
                alcohol INTEGER NOT NULL,
                physical_activity INTEGER NOT NULL,
                previous_disease TEXT,
                previous_surgery TEXT,
                symptoms TEXT,
                probability REAL NOT NULL,
                risk_level TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()

        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username = 'doctor'")
        if not cursor.fetchone():
            hashed_pw = generate_password_hash('Password123', method='pbkdf2:sha256')
            conn.execute("INSERT INTO users (username, password, name) VALUES (?, ?, ?)",
                         ('doctor', hashed_pw, 'Dr. Gayathri Raman'))
            conn.commit()

init_db()

model = joblib.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'prediction_model.pkl'))
scaler = joblib.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'scaler.pkl'))


MEANS = [
    49829.792217247275,  
    19475.272960576607,  
    1.3503512795311419,  
    164.35959739361508,  
    74.13523734119617,   
    126.71377088566125,  
    81.40020385133414,   
    1.3663135670343272,  
    1.2264023879727712,  
    0.0884933202286047,  
    0.05394779949765207, 
    0.8032470605365658,   
    27.52773819692122,   
    45.31356703432711,   
    96.50472619610983,   
    0.34523679516581124  
]

STDS = [
    28835.06088199065,
    2468.090113096947,
    0.47707993089421985,
    8.167565079703493,
    14.294093719588206,
    16.760861605586925,
    9.510800297470594,
    0.6798981784567601,
    0.5722646388991228,
    0.2840110077154094,
    0.2259146618239135,
    0.39754398533487123,
    6.032794496724837,
    11.992434994205796,
    11.044729184822408,
    0.47544542318698474
]

class User(UserMixin):
    def __init__(self, user_id, username, name):
        self.id = user_id
        self.username = username
        self.name = name

@login_manager.user_loader
def load_user(user_id):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        row = cursor.fetchone()
        if row:
            return User(row['id'], row['username'], row['name'])
    return None

def compute_prediction(age_years, gender, height, weight, ap_hi, ap_lo, cholesterol, gluc, smoke, alco, active):
    age_days = age_years * 365.25
    gender_code = 2 if gender.lower() == 'male' else 1
    bmi = weight / ((height / 100) ** 2)
    pp = ap_hi - ap_lo
    map_val = ap_lo + pp / 3
    hypertension = 1 if (ap_hi >= 140 or ap_lo >= 90) else 0

    raw_features = [
        49829.792217247275, 
        age_days,
        gender_code,
        height,
        weight,
        ap_hi,
        ap_lo,
        cholesterol,
        gluc,
        smoke,
        alco,
        active,
        bmi,
        pp,
        map_val,
        hypertension
    ]

    scaled_features = [(val - mean) / std for val, mean, std in zip(raw_features, MEANS, STDS)]

    prob = model.predict_proba([scaled_features])[0][1]
    prediction = int(model.predict([scaled_features])[0])
    
    confidence = prob if prediction == 1 else (1.0 - prob)

    return prob, prediction, confidence

def generate_recommendations(prob, patient_data):
    if prob >= 0.70:
        risk_level = "High Risk"
        tests = ["CBC", "ECG", "Blood Sugar", "Kidney Function Test (BUN/Creatinine)", "Troponin-T", "Coagulation Profile (PT/INR)", "Chest X-Ray"]
        prep = ["ICU Bed Pre-Booked", "Type-Specific Blood cross-matched (2-4 Units)", "Cardiology Clearance Required", "Senior Anesthesiologist Pre-Op Review", "Intraoperative Hemodynamic Monitoring Setup"]
        rec = "Postpone elective surgery. Proceed only after patient stabilization, blood pressure control, and cardiology optimization."
    elif prob >= 0.35:
        risk_level = "Medium Risk"
        tests = ["CBC", "ECG", "Blood Sugar", "Kidney Function Test (BUN/Creatinine)", "Electrolytes (Na+/K+/Cl-)"]
        prep = ["Blood Group & Screen (1-2 Units)", "Cardiology Consultation Clearance", "Standard Anesthesiologist Review", "Preoperative Blood Pressure Control"]
        rec = "Proceed with caution. Request cardiologist clearance and closely monitor blood pressure and heart rate during induction."
    else:
        risk_level = "Low Risk"
        tests = ["CBC", "Blood Sugar", "Routine Urine Analysis"]
        prep = ["Standard Preoperative Anesthesia Consent", "NPO (Nothing by Mouth) for 8 Hours Prior", "Routine Post-Operative Ward Allocation"]
        rec = "Clear for surgery. Proceed with standard perioperative anesthetic protocols."

    risk_factors = []
    if patient_data['age'] >= 60:
        risk_factors.append("Advanced Age (≥ 60)")
    if patient_data['systolic_bp'] >= 140 or patient_data['diastolic_bp'] >= 90:
        risk_factors.append("Active Hypertension")
    if (patient_data['weight'] / ((patient_data['height'] / 100) ** 2)) >= 30:
        risk_factors.append("Clinical Obesity (BMI ≥ 30)")
    if patient_data['glucose'] > 1:
        risk_factors.append("Elevated Blood Glucose")
    if patient_data['cholesterol'] > 1:
        risk_factors.append("Hypercholesterolemia")
    if patient_data['smoking'] == 1:
        risk_factors.append("Active Nicotine Consumption (Smoking)")
    if patient_data['alcohol'] == 1:
        risk_factors.append("Chronic/Regular Alcohol Intake")
    if patient_data['physical_activity'] == 0:
        risk_factors.append("Sedentary Lifestyle")
    if patient_data['previous_disease']:
        risk_factors.append(f"Pre-existing: {patient_data['previous_disease']}")

    return {
        "risk_level": risk_level,
        "required_tests": tests,
        "suggested_preparation": prep,
        "risk_factors": risk_factors,
        "recommendation": rec
    }


@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
        
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        remember = True if request.form.get('remember') else False

        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
            row = cursor.fetchone()
            
            if row and check_password_hash(row['password'], password):
                user = User(row['id'], row['username'], row['name'])
                login_user(user, remember=remember)
                flash('Doctor authenticated successfully.', 'success')
                return redirect(url_for('dashboard'))
            else:
                flash('Invalid credentials. Please verify your Doctor ID and Password.', 'danger')

    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out of system successfully.', 'info')
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    with get_db() as conn:
        cursor = conn.cursor()
        
        total_patients = cursor.execute("SELECT COUNT(*) FROM patients").fetchone()[0]
        high_risk = cursor.execute("SELECT COUNT(*) FROM patients WHERE risk_level = 'High Risk'").fetchone()[0]
        med_risk = cursor.execute("SELECT COUNT(*) FROM patients WHERE risk_level = 'Medium Risk'").fetchone()[0]
        low_risk = cursor.execute("SELECT COUNT(*) FROM patients WHERE risk_level = 'Low Risk'").fetchone()[0]
        
        cursor.execute("SELECT * FROM patients ORDER BY id DESC LIMIT 5")
        recent_patients = [dict(row) for row in cursor.fetchall()]

    return render_template(
        'dashboard.html',
        total_patients=total_patients,
        high_risk=high_risk,
        med_risk=med_risk,
        low_risk=low_risk,
        recent_patients=recent_patients,
        current_date=datetime.now().strftime("%B %d, %Y"),
        doctor_name=current_user.name
    )

@app.route('/patient', methods=['GET', 'POST'])
@login_required
def patient():
    if request.method == 'POST':
        try:
            name = request.form.get('name')
            age = int(request.form.get('age'))
            gender = request.form.get('gender')
            height = float(request.form.get('height'))
            weight = float(request.form.get('weight'))
            systolic_bp = float(request.form.get('systolic_bp'))
            diastolic_bp = float(request.form.get('diastolic_bp'))
            cholesterol = int(request.form.get('cholesterol'))
            glucose = int(request.form.get('glucose'))
            heart_rate = float(request.form.get('heart_rate'))
            smoking = 1 if request.form.get('smoking') else 0
            alcohol = 1 if request.form.get('alcohol') else 0
            physical_activity = 1 if request.form.get('active') else 0
            previous_disease = request.form.get('previous_disease', '')
            previous_surgery = request.form.get('previous_surgery', '')
            symptoms = request.form.get('symptoms', '')

            session['pending_patient'] = {
                'name': name, 'age': age, 'gender': gender, 'height': height, 'weight': weight,
                'systolic_bp': systolic_bp, 'diastolic_bp': diastolic_bp, 'cholesterol': cholesterol,
                'glucose': glucose, 'heart_rate': heart_rate, 'smoking': smoking, 'alcohol': alcohol,
                'physical_activity': physical_activity, 'previous_disease': previous_disease,
                'previous_surgery': previous_surgery, 'symptoms': symptoms
            }
            return redirect(url_for('prediction'))
        except Exception as e:
            flash(f"Form submission failed: {str(e)}", 'danger')

    return render_template('patient.html', current_date=datetime.now().strftime("%B %d, %Y"))

@app.route('/prediction')
@login_required
def prediction():
    if 'pending_patient' not in session:
        return redirect(url_for('patient'))
    return render_template('prediction.html')

@app.route('/run-inference', methods=['POST'])
@login_required
def run_inference():
    if 'pending_patient' not in session:
        return jsonify({'success': False, 'error': 'No patient data found in session.'}), 400

    p = session['pending_patient']
    
    try:
        prob, pred_class, confidence = compute_prediction(
            age_years=p['age'],
            gender=p['gender'],
            height=p['height'],
            weight=p['weight'],
            ap_hi=p['systolic_bp'],
            ap_lo=p['diastolic_bp'],
            cholesterol=p['cholesterol'],
            gluc=p['glucose'],
            smoke=p['smoking'],
            alco=p['alcohol'],
            active=p['physical_activity']
        )

        recs = generate_recommendations(prob, p)

        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO patients (
                    name, age, gender, height, weight, systolic_bp, diastolic_bp,
                    cholesterol, glucose, heart_rate, smoking, alcohol, physical_activity,
                    previous_disease, previous_surgery, symptoms, probability, risk_level
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                p['name'], p['age'], p['gender'], p['height'], p['weight'], p['systolic_bp'], p['diastolic_bp'],
                p['cholesterol'], p['glucose'], p['heart_rate'], p['smoking'], p['alcohol'], p['physical_activity'],
                p['previous_disease'], p['previous_surgery'], p['symptoms'], float(prob), recs['risk_level']
            ))
            patient_id = cursor.lastrowid
            conn.commit()

        p['id'] = patient_id
        p['probability'] = float(prob)
        p['prediction_class'] = pred_class
        p['confidence'] = float(confidence)
        p['risk_level'] = recs['risk_level']
        p['required_tests'] = recs['required_tests']
        p['suggested_preparation'] = recs['suggested_preparation']
        p['risk_factors'] = recs['risk_factors']
        p['recommendation'] = recs['recommendation']
        
        session['completed_patient'] = p
        session.pop('pending_patient', None)

        return jsonify({'success': True, 'patient_id': patient_id})
    except Exception as e:
        return jsonify({'success': False, 'error': f"Inference engine failure: {str(e)}"}), 500

@app.route('/result/<int:patient_id>')
@login_required
def result(patient_id):
    patient_data = None
    if 'completed_patient' in session and session['completed_patient'].get('id') == patient_id:
        patient_data = session['completed_patient']
    else:
        with get_db() as conn:
            row = conn.execute("SELECT * FROM patients WHERE id = ?", (patient_id,)).fetchone()
            if row:
                p = dict(row)
                prob = p['probability']
                recs = generate_recommendations(prob, p)
                
                patient_data = {
                    'id': p['id'],
                    'name': p['name'],
                    'age': p['age'],
                    'gender': p['gender'],
                    'height': p['height'],
                    'weight': p['weight'],
                    'systolic_bp': p['systolic_bp'],
                    'diastolic_bp': p['diastolic_bp'],
                    'cholesterol': p['cholesterol'],
                    'glucose': p['glucose'],
                    'heart_rate': p['heart_rate'],
                    'smoking': p['smoking'],
                    'alcohol': p['alcohol'],
                    'physical_activity': p['physical_activity'],
                    'previous_disease': p['previous_disease'],
                    'previous_surgery': p['previous_surgery'],
                    'symptoms': p['symptoms'],
                    'probability': prob,
                    'prediction_class': 1 if prob >= 0.5 else 0,
                    'confidence': prob if prob >= 0.5 else (1.0 - prob),
                    'risk_level': p['risk_level'],
                    'required_tests': recs['required_tests'],
                    'suggested_preparation': recs['suggested_preparation'],
                    'risk_factors': recs['risk_factors'],
                    'recommendation': recs['recommendation']
                }

    if not patient_data:
        flash("Patient clinical record not found.", "danger")
        return redirect(url_for('dashboard'))

    return render_template('result.html', p=patient_data)

@app.route('/report/<int:patient_id>')
@login_required
def report(patient_id):
    patient_data = None
    with get_db() as conn:
        row = conn.execute("SELECT * FROM patients WHERE id = ?", (patient_id,)).fetchone()
        if row:
            p = dict(row)
            prob = p['probability']
            recs = generate_recommendations(prob, p)
            
            patient_data = {
                'id': p['id'],
                'name': p['name'],
                'age': p['age'],
                'gender': p['gender'],
                'height': p['height'],
                'weight': p['weight'],
                'systolic_bp': p['systolic_bp'],
                'diastolic_bp': p['diastolic_bp'],
                'cholesterol': p['cholesterol'],
                'glucose': p['glucose'],
                'heart_rate': p['heart_rate'],
                'smoking': p['smoking'],
                'alcohol': p['alcohol'],
                'physical_activity': p['physical_activity'],
                'previous_disease': p['previous_disease'],
                'previous_surgery': p['previous_surgery'],
                'symptoms': p['symptoms'],
                'probability': prob,
                'confidence': prob if prob >= 0.5 else (1.0 - prob),
                'risk_level': p['risk_level'],
                'required_tests': recs['required_tests'],
                'suggested_preparation': recs['suggested_preparation'],
                'risk_factors': recs['risk_factors'],
                'recommendation': recs['recommendation'],
                'created_at': datetime.strptime(p['created_at'], "%Y-%m-%d %H:%M:%S").strftime("%B %d, %Y at %I:%M %p") if ' ' in p['created_at'] else p['created_at']
            }

    if not patient_data:
        flash("Clinical report not found.", "danger")
        return redirect(url_for('dashboard'))

    return render_template('report.html', p=patient_data, doctor_name=current_user.name, current_date=datetime.now().strftime("%B %d, %Y"))

@app.route('/records')
@login_required
def records():
    page = request.args.get('page', 1, type=int)
    per_page = 20
    offset = (page - 1) * per_page

    with get_db() as conn:
        cursor = conn.cursor()
        total_count = cursor.execute("SELECT COUNT(*) FROM patients").fetchone()[0]
        cursor.execute("SELECT * FROM patients ORDER BY id DESC LIMIT ? OFFSET ?", (per_page, offset))
        patients = [dict(row) for row in cursor.fetchall()]

    total_pages = max(1, (total_count + per_page - 1) // per_page)

    return render_template(
        'records.html',
        patients=patients,
        total_count=total_count,
        page=page,
        total_pages=total_pages,
        current_date=datetime.now().strftime("%B %d, %Y")
    )

@app.route('/archive')
@login_required
def archive():
    page = request.args.get('page', 1, type=int)
    per_page = 20
    offset = (page - 1) * per_page

    with get_db() as conn:
        cursor = conn.cursor()
        total_count = cursor.execute("SELECT COUNT(*) FROM patients").fetchone()[0]
        high_count = cursor.execute("SELECT COUNT(*) FROM patients WHERE risk_level = 'High Risk'").fetchone()[0]
        med_count = cursor.execute("SELECT COUNT(*) FROM patients WHERE risk_level = 'Medium Risk'").fetchone()[0]
        low_count = cursor.execute("SELECT COUNT(*) FROM patients WHERE risk_level = 'Low Risk'").fetchone()[0]
        cursor.execute("SELECT * FROM patients ORDER BY id DESC LIMIT ? OFFSET ?", (per_page, offset))
        reports = [dict(row) for row in cursor.fetchall()]

    total_pages = max(1, (total_count + per_page - 1) // per_page)

    return render_template(
        'archive.html',
        reports=reports,
        total_count=total_count,
        high_count=high_count,
        med_count=med_count,
        low_count=low_count,
        page=page,
        total_pages=total_pages,
        current_date=datetime.now().strftime("%B %d, %Y")
    )

@app.route('/settings', methods=['GET', 'POST'])
@login_required
def settings():
    if request.method == 'POST':
        current_password = request.form.get('current_password')
        new_password = request.form.get('new_password')
        confirm_password = request.form.get('confirm_password')

        if new_password != confirm_password:
            flash('New passwords do not match.', 'danger')
        elif len(new_password) < 6:
            flash('New password must be at least 6 characters.', 'danger')
        else:
            with get_db() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM users WHERE id = ?", (current_user.id,))
                row = cursor.fetchone()
                if row and check_password_hash(row['password'], current_password):
                    hashed = generate_password_hash(new_password, method='pbkdf2:sha256')
                    conn.execute("UPDATE users SET password = ? WHERE id = ?", (hashed, current_user.id))
                    conn.commit()
                    flash('Password updated successfully.', 'success')
                else:
                    flash('Current password is incorrect.', 'danger')

        return redirect(url_for('settings'))

    with get_db() as conn:
        cursor = conn.cursor()
        total_patients = cursor.execute("SELECT COUNT(*) FROM patients").fetchone()[0]
        cursor.execute("SELECT created_at FROM patients ORDER BY id DESC LIMIT 1")
        last_row = cursor.fetchone()
        last_inference_date = last_row['created_at'][:10] if last_row else 'No screenings yet'

    return render_template(
        'settings.html',
        doctor_name=current_user.name,
        total_patients=total_patients,
        last_inference_date=last_inference_date,
        current_date=datetime.now().strftime("%B %d, %Y")
    )

@app.route('/api/status')
@login_required
def system_status():
    status = {
        'status': 'healthy',
        'db_connected': True,
        'model_loaded': model is not None,
        'scaler_loaded': scaler is not None,
        'timestamp': datetime.now().isoformat()
    }
    return jsonify(status)

@app.route('/api/risk-distribution')
@login_required
def risk_distribution():
    with get_db() as conn:
        cursor = conn.cursor()
        high = cursor.execute("SELECT COUNT(*) FROM patients WHERE risk_level = 'High Risk'").fetchone()[0]
        med = cursor.execute("SELECT COUNT(*) FROM patients WHERE risk_level = 'Medium Risk'").fetchone()[0]
        low = cursor.execute("SELECT COUNT(*) FROM patients WHERE risk_level = 'Low Risk'").fetchone()[0]
        
    return jsonify({
        'labels': ['Low Risk', 'Medium Risk', 'High Risk'],
        'values': [low, med, high]
    })

@app.route('/api/stats')
@login_required
def stats_summary():
    with get_db() as conn:
        cursor = conn.cursor()
        total = cursor.execute("SELECT COUNT(*) FROM patients").fetchone()[0]
        if total == 0:
            return jsonify({
                'total': 0,
                'high_pct': 0,
                'med_pct': 0,
                'low_pct': 0,
                'monthly_trend': [0]*6
            })
            
        high = cursor.execute("SELECT COUNT(*) FROM patients WHERE risk_level = 'High Risk'").fetchone()[0]
        med = cursor.execute("SELECT COUNT(*) FROM patients WHERE risk_level = 'Medium Risk'").fetchone()[0]
        low = cursor.execute("SELECT COUNT(*) FROM patients WHERE risk_level = 'Low Risk'").fetchone()[0]
        
    return jsonify({
        'total': total,
        'high_pct': round((high / total) * 100, 1),
        'med_pct': round((med / total) * 100, 1),
        'low_pct': round((low / total) * 100, 1),
    })

if __name__ == '__main__':
    import socket

    def find_free_port(start=5001, end=5010):
        for port in range(start, end + 1):
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                try:
                    s.bind(('127.0.0.1', port))
                    return port
                except OSError:
                    continue
        raise RuntimeError(f'No free port found between {start} and {end}')

    port = int(os.environ.get('PORT', find_free_port()))
    print(f'Open http://127.0.0.1:{port}')
    app.run(host='0.0.0.0', port=port, debug=True)
