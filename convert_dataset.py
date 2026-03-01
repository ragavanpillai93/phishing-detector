import pandas as pd

data = pd.read_csv("dataset.csv")

# Convert text labels to numbers
data['label'] = data['label'].replace({
    'phishing': 0,
    'legitimate': 1
})

data.to_csv("dataset.csv", index=False)

print("Dataset converted successfully!")