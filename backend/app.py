import pandas as pd
from flask import Flask, request, jsonify
from flask_cors import CORS
import joblib
import os
import numpy as np

app = Flask(__name__)
CORS(app)

# Function to provide disease-specific advice
def get_advice(disease):
    advice_map = {
        "Diabetes": "Monitor water intake and urination. Provide a balanced diet and regular insulin as prescribed by your vet.",
        "Hyperthyroidism": "Weight loss despite good appetite is common. Medication, radioactive iodine therapy, or surgery may be recommended.",
        "Kidney Disease": "Ensure fresh water is always available. Follow the special renal diet prescribed by your vet.",
        "Respiratory Infection": "Keep your cat in a warm, humid environment. Complete the full course of antibiotics if prescribed."
    }
    
    # Return specific advice if available, otherwise return general advice
    return advice_map.get(disease, "Consult a veterinarian for proper diagnosis and treatment.")

# Load the trained model and column order
model_path = os.path.join(os.path.dirname(__file__), "../model/cat_model.pkl")
column_order_path = os.path.join(os.path.dirname(__file__), "../model/column_order.pkl")

model = joblib.load(model_path)

# Load column order if it exists, otherwise use default columns
try:
    expected_columns = joblib.load(column_order_path)
    print(f"Loaded column order from file: {expected_columns}")
except FileNotFoundError:
    # Fallback to default columns if file doesn't exist
    expected_columns = [
        "Age", "Sex", "Breed", "Weight", "Neutered", "Vaccination_Status", 
        "Vomiting", "Lethargy", "Loss_of_Appetite", "Sneezing", "Coughing",
        "Increased_Thirst", "Frequent_Urination", "Diarrhea", "Skin_Lesions", 
        "Abnormal_Grooming", "Previous_Medical_History", "Environmental_Exposure", 
        "Current_Medications"
    ]
    print("Using default column order")

@app.route("/predict", methods=["POST"])
def predict():
    try:
        data = request.json  # incoming JSON from frontend
        print("Received data:", data)

        # Check if all required columns are present
        for col in expected_columns:
            if col not in data:
                data[col] = 0  # Default value for missing columns

        # Convert input to DataFrame
        df = pd.DataFrame([data])
        print("DataFrame created with columns:", df.columns.tolist())

        # Convert all values to numeric types
        for col in df.columns:
            if col in ['Sex', 'Breed', 'Neutered', 'Vaccination_Status', 
                      'Previous_Medical_History', 'Environmental_Exposure', 
                      'Current_Medications']:
                # For categorical columns, convert to category codes
                df[col] = df[col].astype(str).astype('category').cat.codes
            else:
                # For numeric columns, convert to float
                df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)

        # Reorder columns to match the expected order
        df = df[expected_columns]
        print("Reordered DataFrame columns:", df.columns.tolist())

        # Predict
        prediction = model.predict(df)[0]
        print("Prediction result:", prediction)
        
        # Get prediction probabilities if available
        try:
            probabilities = model.predict_proba(df)[0]
            max_prob = np.max(probabilities) * 100
            confidence = f"{max_prob:.2f}%"
        except:
            confidence = "N/A"
            
        # Get disease-specific advice
        advice = get_advice(prediction)

        response = {
            "disease": prediction,
            "confidence": confidence,
            "advice": advice
        }
        
        print(f"Predicted disease: {prediction} with confidence {confidence}")
        return jsonify(response)
    except Exception as e:
        print(f"Error in prediction: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    app.run(debug=True)
