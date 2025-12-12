from flask import Flask, request, jsonify
import pandas as pd
import joblib

app = Flask(__name__)

# -------------------- Load ML Model --------------------
MODEL_PATH = "ml_model/job_recommender.pkl"
try:
    model = joblib.load(MODEL_PATH)
    print("ML model loaded successfully")
except Exception as e:
    print("Failed to load ML model:", e)
    model = None

# -------------------- Keyword scoring dictionaries --------------------
oop_keywords = {"class":20, "object":20, "inheritance":20, "polymorphism":20, "encapsulation":20}
ml_keywords = {"overfitting":20, "regularization":20, "gradient descent":20, "cross-validation":20}
sql_keywords = {"select":20, "from":10, "count":20, "join":20, "group by":20}
communication_keywords = {"team":20, "lead":20, "client":20, "deadline":20, "problem-solving":20}

def keyword_score(answer, keywords):
    score = 0
    answer = (answer or "").lower()
    for kw, pts in keywords.items():
        if kw.lower() in answer:
            score += pts
    return min(score, 100) 

# -------------------- Prediction Route --------------------
@app.route("/predict", methods=["POST"])
def predict():
    if not model:
        return jsonify({"error": "Model not loaded"}), 500

    data = request.json or {}

    # -------------------- Feature Preparation --------------------
    features = [
        int(data.get("python_skill",0)),
        int(data.get("javascript_skill",0)),
        int(data.get("cpp_skill",0)),
        int(data.get("api_skill",0)),
        int(data.get("debugging_skill",0)),
        int(data.get("cs_fundamentals",0)),
        int(data.get("ml_skill",0)) + keyword_score(data.get("ml_models_used",""), ml_keywords),
        int(data.get("statistics_skill",0)),
        int(data.get("data_cleaning_skill",0)),
        int(data.get("viz_skill",0)),
        int(data.get("sql_skill",0)) + keyword_score(data.get("sql_count_users",""), sql_keywords),
        int(data.get("etl_skill",0)),
        int(data.get("presentation_skill",0)),
        int(data.get("leadership",0)),
        keyword_score(data.get("oop_explanation",""), oop_keywords),
        keyword_score(data.get("teamwork",""), communication_keywords)
    ]

    feature_order = [
        "python_skill","javascript_skill","cpp_skill","api_skill","debugging_skill",
        "cs_fundamentals","ml_skill","statistics_skill","data_cleaning_skill","viz_skill",
        "sql_skill","etl_skill","presentation_skill","leadership",
        "oop_score","communication_score"
    ]

    input_df = pd.DataFrame([features], columns=feature_order)

    try:
        prediction = model.predict(input_df)[0]
    except Exception as e:
        return jsonify({"error": f"Prediction failed: {e}"}), 500

    return jsonify({"recommended_job": prediction})

# -------------------- Run App --------------------
if __name__ == "__main__":
    app.run(port=5001, debug=True)
