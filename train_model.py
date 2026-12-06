import pandas as pd
import joblib
import time

from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import accuracy_score, f1_score

print("Loading SymptomCare dataset...")

# 1. Load dataset
df = pd.read_csv("disease_dataset.csv")

# 2. Clean dataset
df = df.drop_duplicates()
df = df.dropna(subset=["diseases"])
df["diseases"] = df["diseases"].astype(str).str.strip()

print("Original dataset shape:", df.shape)

# 3. Remove disease classes with fewer than 5 records
counts = df["diseases"].value_counts()

valid_diseases = counts[counts >= 5].index

removed_diseases = len(counts) - len(valid_diseases)

df = df[df["diseases"].isin(valid_diseases)].copy()

print("Rare disease classes removed:", removed_diseases)
print("Remaining diseases:", df["diseases"].nunique())
print("Cleaned dataset shape:", df.shape)

# 4. Separate symptoms and disease labels
X = df.drop("diseases", axis=1)
y = df["diseases"]

X = X.apply(pd.to_numeric, errors="coerce").fillna(0)
X = X.astype("uint8")

feature_names = X.columns.tolist()

# 5. Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("\nTraining records:", len(X_train))
print("Testing records:", len(X_test))

# 6. Define ML models
models = {
    "Decision Tree": DecisionTreeClassifier(
        max_depth=30,
        min_samples_leaf=2,
        random_state=42
    ),

    "Naive Bayes": MultinomialNB()
}

results = {}

# 7. Train and evaluate models
for name, model in models.items():

    print("\nTraining", name, "...")
    start = time.time()

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)

    f1 = f1_score(
        y_test,
        predictions,
        average="macro",
        zero_division=0
    )

    results[name] = {
        "model": model,
        "accuracy": accuracy,
        "f1": f1
    }

    print("Accuracy:", round(accuracy * 100, 2), "%")
    print("Macro F1-score:", round(f1, 4))
    print("Time taken:", round(time.time() - start, 2), "seconds")

# 8. Select best model
best_name = max(
    results,
    key=lambda name: results[name]["f1"]
)

best_model = results[best_name]["model"]

# 9. Save trained model
joblib.dump(
    {
        "model": best_model,
        "model_name": best_name,
        "features": feature_names
    },
    "disease_model.pkl"
)

print("\n================================")
print("SYMPTOMCARE MODEL TRAINED!")
print("Best model:", best_name)
print("Accuracy:", round(
    results[best_name]["accuracy"] * 100, 2
), "%")
print("Model saved successfully!")
print("================================")
