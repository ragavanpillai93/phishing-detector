# train_model.py

import pandas as pd
import re
import pickle
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, accuracy_score

print("Loading dataset...")

# Make sure dataset.csv is inside same folder
data = pd.read_csv("dataset.csv")

print("\nDataset Loaded Successfully!")
print("Total rows:", len(data))

print("\nLabel Distribution:")
print(data['label'].value_counts())


# 🔥 Feature Extraction Function
def extract_features(url):
    return [
        len(url),                     # URL length
        url.count('.'),               # Dot count
        url.count('-'),               # Dash count
        url.count('@'),               # @ symbol
        url.count('?'),               # Question mark
        url.count('='),               # Equal symbol
        1 if url.startswith("https") else 0,   # HTTPS usage
        1 if re.search(r"\d", url) else 0      # Contains number
    ]


print("\nExtracting features...")

X = data['url'].apply(extract_features).tolist()
y = data['label']

print("\nSplitting dataset...")

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

print("\nTraining model...")

model = RandomForestClassifier(
    n_estimators=300,
    max_depth=None,
    class_weight="balanced",
    random_state=42
)

model.fit(X_train, y_train)

print("\nTesting model...")

y_pred = model.predict(X_test)

accuracy = accuracy_score(y_test, y_pred)
print("\nModel Accuracy:", round(accuracy * 100, 2), "%")

print("\nClassification Report:")
print(classification_report(y_test, y_pred))

# Save model
pickle.dump(model, open("url_model.pkl", "wb"))

print("\nModel saved successfully as url_model.pkl")
print("Training Completed Successfully!")