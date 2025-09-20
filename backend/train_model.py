import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, accuracy_score
import joblib
import os

# Create model directory if it doesn't exist
os.makedirs("../model", exist_ok=True)

# Load dataset
print("Loading dataset...")
data_path = os.path.join(os.path.dirname(__file__), "../data/cat_diseases.csv.csv")
df = pd.read_csv(data_path)

# Drop ID column (not useful for prediction)
df = df.drop("Cat_ID", axis=1)

# Print dataset information
print(f"Dataset shape: {df.shape}")

# Display disease distribution
disease_counts = df['Disease_Diagnosis'].value_counts()
print("\nDisease Distribution:")
print(disease_counts)

# Process categorical features
categorical_cols = ['Sex', 'Breed', 'Neutered', 'Vaccination_Status', 
                   'Previous_Medical_History', 'Environmental_Exposure', 
                   'Current_Medications']

# Save categorical columns for prediction
categorical_cols_path = os.path.join(os.path.dirname(__file__), "../model/categorical_cols.pkl")
joblib.dump(categorical_cols, categorical_cols_path)
print(f"\nSaved categorical columns to {categorical_cols_path}")

# Convert all non-numeric columns to category codes
for col in df.columns:
    if col != 'Disease_Diagnosis' and df[col].dtype == 'object':
        print(f"Converting {col} to category codes")
        df[col] = df[col].astype('category').cat.codes

# Split features and target
X = df.drop('Disease_Diagnosis', axis=1)
y = df['Disease_Diagnosis']

# Save column order for prediction
column_order = X.columns.tolist()
column_order_path = os.path.join(os.path.dirname(__file__), "../model/column_order.pkl")
joblib.dump(column_order, column_order_path)
print(f"\nSaved column order to {column_order_path}")

# Split the data
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Train a Random Forest model with class balancing
model = RandomForestClassifier(n_estimators=100, random_state=42, class_weight='balanced')
print("Training the model...")
model.fit(X_train, y_train)

# Evaluate the model
y_pred = model.predict(X_test)
accuracy = accuracy_score(y_test, y_pred)
print(f"\nTest set accuracy: {accuracy:.2f}")

# Print classification report
print("\nClassification Report:")
print(classification_report(y_test, y_pred))

# Save the model
model_path = os.path.join(os.path.dirname(__file__), "../model/cat_model.pkl")
joblib.dump(model, model_path)
print(f"\n✅ Model saved to {model_path}")

print("\nTraining completed successfully!")
