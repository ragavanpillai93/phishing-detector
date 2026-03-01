import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
import joblib
from url_features import extract_url_features

# Load dataset
data = pd.read_csv("url_dataset_10000.csv")

# Convert URLs to features
X = []
for url in data["url"]:
    X.append(extract_url_features(url))

y = data["label"]

# Split data
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# Create model
model = RandomForestClassifier(n_estimators=100)

# Train
model.fit(X_train, y_train)

# Predict
y_pred = model.predict(X_test)

# Accuracy
accuracy = accuracy_score(y_test, y_pred)
print("Accuracy:", accuracy * 100, "%")

# Save model
joblib.dump(model, "url_model.pkl")
print("Model saved successfully!")