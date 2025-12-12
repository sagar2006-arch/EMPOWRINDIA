import joblib
import pandas as pd

# Load trained model
model = joblib.load("ml_model/job_recommender.pkl")

# Columns must match training CSV after preprocessing
columns = [
    "python_skill", "javascript_skill", "cpp_skill", "api_skill", "debugging_skill",
    "cs_fundamentals", "ml_skill", "statistics_skill", "data_cleaning_skill",
    "viz_skill", "sql_skill", "etl_skill", "presentation_skill", "leadership",
    "oop_score", "communication_score"
]

# Example input for a candidate (numeric values)
# Replace these values with the actual candidate's scores
frontend_input = [
    20,  # python_skill
    90,  # javascript_skill
    10,  # cpp_skill
    40,  # api_skill
    30,  # debugging_skill
    50,  # cs_fundamentals
    10,  # ml_skill
    5,   # statistics_skill
    10,  # data_cleaning_skill
    30,  # viz_skill
    15,  # sql_skill
    10,  # etl_skill
    40,  # presentation_skill
    20,  # leadership
    27,  # oop_score
    39   # communication_score
]

# Convert to DataFrame
input_df = pd.DataFrame([frontend_input], columns=columns)

# Predict job role
predicted_job = model.predict(input_df)[0]
print("Predicted Job Role:", predicted_job)
