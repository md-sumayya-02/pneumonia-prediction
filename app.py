import os
from flask import Flask, jsonify, request
from flask_cors import CORS
from werkzeug.utils import secure_filename
import mysql.connector
from dotenv import load_dotenv
from datetime import datetime
import imgprocessing as i
import joblib
import tensorflow as tf
from tensorflow.keras.models import load_model

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)  # Allow cross-origin requests from frontend

app.config["UPLOADED_PHOTOS_DEST"] = "static/images"

# MySQL connection utility
def get_db_connection():
    conn = mysql.connector.connect(
        database=os.getenv('DB_NAME'),
        user=os.getenv('DB_USER'),
        password=os.getenv('DB_PASS'),
        host=os.getenv('DB_HOST'),
        port=os.getenv('DB_PORT')
    )
    return conn

# Ensure the upload directory exists
os.makedirs(app.config["UPLOADED_PHOTOS_DEST"], exist_ok=True)

# Initialize Database Schema
def init_db():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('''
        CREATE TABLE IF NOT EXISTS patients (
            id INT AUTO_INCREMENT PRIMARY KEY,
            patient_id VARCHAR(50) UNIQUE NOT NULL,
            name VARCHAR(100) NOT NULL,
            age_gender VARCHAR(50) NOT NULL,
            mobile_no VARCHAR(20),
            image_path TEXT,
            last_scan_date DATE,
            risk_level VARCHAR(50) DEFAULT 'N/A',
            status VARCHAR(50) DEFAULT 'warning',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    ''')
    
    # Ensure mobile_no and image_path columns exist if table was created previously
    try:
        cur.execute("ALTER TABLE patients ADD COLUMN IF NOT EXISTS mobile_no VARCHAR(20);")
        cur.execute("ALTER TABLE patients ADD COLUMN IF NOT EXISTS image_path TEXT;")
    except:
        pass
        
    conn.commit()
    cur.close()
    conn.close()
    print("Database initialized successfully.")

try:
    init_db()
except Exception as e:
    print(f"Warning: Could not initialize database: {e}")

# Load models at startup
print("Loading Models...")
try:
    # Try loading the new CNN model
    if os.path.exists('models/cnn_model.h5'):
        model = load_model('models/cnn_model.h5')
        model_type = "CNN"
        print("CNN Model loaded successfully!")
    else:
        # Fallback to MLP if CNN doesn't exist yet
        model = joblib.load('models/fallback_model.pkl')
        model_type = "MLP"
        print("Fallback MLP Model loaded successfully!")
except Exception as e:
    print(f"Error loading models: {e}")
    model = None
    model_type = "None"

@app.route("/api/patients", methods=["GET"])
def get_patients():
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute('SELECT patient_id, name, age_gender, mobile_no, image_path, last_scan_date, risk_level, status FROM patients ORDER BY created_at DESC;')
        rows = cur.fetchall()
        patients = []
        for row in rows:
            patients.append({
                "id": row[0],
                "name": row[1],
                "age": row[2],
                "mobile": row[3] or "N/A",
                "image": row[4] or "",
                "date": row[5].strftime("%Y-%m-%d") if row[5] else "N/A",
                "risk": row[6],
                "status": row[7]
            })
        cur.close()
        conn.close()
        return jsonify(patients)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/analyze", methods=["POST"])
def analyze():
    if "photo" not in request.files:
        return jsonify({"error": "No photo provided"}), 400
    
    file = request.files["photo"]
    if file.filename == '':
        return jsonify({"error": "No file selected"}), 400
        
    # Get patient details from form
    patient_name = request.form.get("patientName", "Unknown")
    patient_age = request.form.get("patientAge", "N/A")
    patient_mobile = request.form.get("patientMobile", "N/A")
    
    filename = secure_filename(file.filename)
    if not filename:
        filename = "xray.jpg"
    
    # Add timestamp to filename to avoid collisions
    import time
    filename = f"{int(time.time())}_{filename}"
        
    filepath = os.path.join(app.config["UPLOADED_PHOTOS_DEST"], filename)
    file.save(filepath)
    print("Saved file to:", filepath)
    
    try:
        x = i.getPixelAsRowVector(filepath)
        
        prediction = model.predict(x)
        
        if model_type == "CNN":
            # CNN output is a probability between 0 and 1
            probability = float(prediction[0][0])
            predicted_class = 1 if probability > 0.5 else 0
            risk_percentage = int(probability * 100)
        else:
            # Fallback for MLP
            predicted_class = int(prediction[0])
            risk_percentage = 92 if predicted_class == 1 else 8 # Adjusted defaults
        
        # Model mapping: 1 for Pneumonia, 0 for Normal
        condition = "Pneumonia Detected" if predicted_class == 1 else "Normal Lungs"
        
        # Categorize Risk Level: High, Medium, Low
        if risk_percentage >= 70:
            risk_label = "High"
            status = "danger"
        elif risk_percentage >= 30:
            risk_label = "Medium"
            status = "warning"
        else:
            risk_label = "Low"
            status = "success"
        
        # Dynamic diagnostic message and details
        if predicted_class == 1:
            message = "Opacity detected in lung fields consistent with infection patterns. Clinical correlation is recommended."
            risk_description = f"{risk_label} Risk ({risk_percentage}%) - Potential Pneumonia"
            reason_title = "Analysis Reasoning (Pneumonia Detected)"
            reason_details = [
                "Presence of alveolar opacities or consolidation in lung regions.",
                "Increased radiopacity consistent with fluid accumulation or lobar involvement.",
                "Blurred cardiopulmonary borders or diaphragmatic silhouettes."
            ]
            precautions = [
                "Wear a surgical mask to prevent potential spread of infection.",
                "Maintain strict hand hygiene and use sanitizers frequently.",
                "Ensure adequate rest and high fluid intake.",
                "Monitor oxygen saturation (SpO2) levels regularly."
            ]
            actions = [
                "Schedule a follow-up consultation with a Pulmonologist immediately.",
                "Undergo clinical laboratory tests (CBC, CRP) as advised by a physician.",
                "Isolate from vulnerable individuals until a final diagnosis is confirmed."
            ]
        else:
            message = "Clear lung fields with no significant opacities detected. Normal respiratory profile."
            risk_description = f"{risk_label} Risk ({risk_percentage}%) - Normal Lungs"
            reason_title = "Analysis Reasoning (Normal)"
            reason_details = [
                "Clear lung parenchyma without evidence of active consolidation.",
                "Cardiomediastinal silhouette remains within normal limits.",
                "Well-defined costophrenic angles and hemidiaphragms."
            ]
            precautions = [
                "Continue maintaining standard respiratory hygiene.",
                "Pursue regular physical activity and a balanced diet."
            ]
            actions = [
                "No immediate clinical action required.",
                "Retain this report for future health comparisons."
            ]
        
        # Save new patient record to database
        import random
        patient_id = f"PT-{random.randint(1000, 9999)}"
        
        try:
            conn = get_db_connection()
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO patients (patient_id, name, age_gender, mobile_no, image_path, last_scan_date, risk_level, status) VALUES (%s, %s, %s, %s, %s, CURRENT_DATE, %s, %s);",
                (patient_id, patient_name, patient_age, patient_mobile, filename, risk_label, status)
            )
            conn.commit()
            cur.close()
            conn.close()
            print(f"Record saved for {patient_name} ({patient_id})")
        except Exception as db_err:
            print(f"Error saving to database: {db_err}")
        
        return jsonify({
            "success": True,
            "prediction": predicted_class,
            "condition": condition,
            "risk": risk_percentage,
            "risk_label": risk_label,
            "risk_description": risk_description,
            "message": message,
            "reason_title": reason_title,
            "reason_details": reason_details,
            "precautions": precautions,
            "actions": actions,
            "patient": {
                "name": patient_name,
                "age": patient_age,
                "mobile": patient_mobile,
                "id": patient_id
            }
        })
    except Exception as e:
        print("Error during processing:", e)
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8000, debug=True)
