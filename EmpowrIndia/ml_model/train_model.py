import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
import joblib

# -------------------- Step 1: Load dataset --------------------
df = pd.read_csv("dataset/skill_training_data.csv")

# Features and target
X = df.drop("job_role", axis=1)
y = df["job_role"]

# -------------------- Step 2: Train/Test Split --------------------
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# -------------------- Step 3: Create Pipeline --------------------
# RandomForest doesn't require scaling, but keeping StandardScaler is fine if you plan to switch models later
pipeline = Pipeline([
    ("scaler", StandardScaler()),  
    ("model", RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1))
])

# -------------------- Step 4: Train Model --------------------
pipeline.fit(X_train, y_train)

# -------------------- Step 5: Evaluate Model --------------------
y_pred = pipeline.predict(X_test)
print("---- Model Performance ----")
print("Accuracy:", accuracy_score(y_test, y_pred))
print("\nClassification Report:\n", classification_report(y_test, y_pred))
print("\nConfusion Matrix:\n", confusion_matrix(y_test, y_pred))

# -------------------- Step 6: Save Model --------------------
joblib.dump(pipeline, "ml_model/job_recommender.pkl")
print("Model trained and saved at 'ml_model/job_recommender.pkl'!")
