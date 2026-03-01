from flask import Flask, render_template, request
import pickle
import re
import numpy as np

app = Flask(__name__)
model = pickle.load(open("model.pkl", "rb"))

def extract_features(url):
    length = len(url)
    has_at = 1 if "@" in url else 0
    has_https = 1 if "https" in url else 0
    dots = url.count(".")
    has_ip = 1 if re.match(r"^\d{1,3}\.", url) else 0

    return np.array([[length, has_at, has_https, dots, has_ip]])

@app.route("/", methods=["GET", "POST"])
def home():
    prediction = None

    if request.method == "POST":
        url = request.form["url"]
        features = extract_features(url)
        result = model.predict(features)

        if result[0] == 1:
            prediction = "⚠️ Phishing Website Detected!"
        else:
            prediction = "✅ Safe Website"

    return render_template("index.html", prediction=prediction)

if __name__ == "__main__":
    app.run(debug=True)