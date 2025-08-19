from flask import Flask, request, jsonify
import pandas as pd
import joblib
import os

app = Flask(__name__)

# Load model and scaler
model = joblib.load('random_forest_model.pkl')
scaler = joblib.load('scaler.pkl')
excel_path = "c:\\Users\\Anbazhagan R\\Desktop\\DIABETC\\backend\\PATIENT_DETAILS.xlsx"

print("Excel path set to:", excel_path)

@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.json
        print('Received data:', data)
        input_data = [
            data['Pregnancies'], data['Glucose'], data['BloodPressure'],
            data['SkinThickness'], data['Insulin'], data['BMI'],
            data['DiabetesPedigreeFunction'], data['Age']
        ]
        print('Input data:', input_data)
        std_data = scaler.transform([input_data])
        predicted_glucose = model.predict(std_data)[0]
        if predicted_glucose < 70:
            diabetic_status = 'Hypoglycemic'
            health_scheme = 'PMBJP'
        elif 70 <= predicted_glucose <= 110:
            diabetic_status = 'Normal'
            health_scheme = 'Regular check-ups'
        else:
            diabetic_status = 'Hyperglycemic'
            health_scheme = 'PMJAY'
        record = {
            "Patient Name": data['PatientName'],
            "Patient ID": data['PatientID'],
            "Pregnancies": data['Pregnancies'],
            "Glucose": data['Glucose'],
            "Blood Pressure": data['BloodPressure'],
            "Skin Thickness": data['SkinThickness'],
            "Insulin": data['Insulin'],
            "BMI": data['BMI'],
            "Diabetes Pedigree Function": data['DiabetesPedigreeFunction'],
            "Age": data['Age'],
            "Predicted Glucose Level": predicted_glucose,
            "Diabetic Status": diabetic_status,
            "Health Scheme": health_scheme
        }
        df = pd.DataFrame([record])
        if os.path.exists(excel_path):
            existing = pd.read_excel(excel_path)
            df = pd.concat([existing, df], ignore_index=True)
        df.to_excel(excel_path, index=False)
        return jsonify({
            "PredictedGlucose": predicted_glucose,
            "DiabeticStatus": diabetic_status,
            "HealthScheme": health_scheme
        })
    except Exception as e:
        print('Error in /predict:', e)
        return jsonify({'error': str(e)}), 500

@app.route('/patients', methods=['GET'])
def patients():
    if os.path.exists(excel_path):
        df = pd.read_excel(excel_path)
        return df.to_json(orient='records')
    return jsonify([])



# Serve index.html as homepage
from flask import send_from_directory

@app.route('/')
def home():
    return send_from_directory('static', 'index.html')

if __name__ == '__main__':
    app.run(debug=True)
