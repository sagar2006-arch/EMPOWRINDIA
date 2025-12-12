import pandas as pd

# Read your current CSV file
df = pd.read_csv("dataset/skill_training_data.csv")

# Add new columns with default value 0
df["oop_score"] = 0
df["communication_score"] = 0

# Save the updated CSV
df.to_csv("your_dataset_updated.csv", index=False)

print("Updated CSV file created")
