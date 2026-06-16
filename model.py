import pickle
from sklearn.ensemble import RandomForestClassifier
from sklearn.datasets import make_classification

print("Training model...")

X, y = make_classification(
    n_samples=1000,
    n_features=10,
    random_state=42
)

model = RandomForestClassifier(
    n_estimators=100,
    random_state=42
)
model.fit(X, y)

with open('model.pkl', 'wb') as f:
    pickle.dump(model, f)

print("✅ Model saved!")