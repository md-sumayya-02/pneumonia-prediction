"""
Train a real pneumonia detection model using the available dataset.
"""
import pandas as pd
import numpy as np
from sklearn.neural_network import MLPClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
import joblib

print("Loading dataset...")
df = pd.read_csv('data/csv/test.csv', index_col=0)
print(f"Dataset shape: {df.shape}")
print(f"Label column values: {df['type'].unique()}")
print(f"Label distribution:\n{df['type'].value_counts()}")

# Separate features and labels
X = df.drop(columns=['type']).values
y = (df['type'] != 'Normal').astype(int).values  # 1 = Pneumonia, 0 = Normal

print(f"\nFeatures shape: {X.shape}")
print(f"Labels: {np.unique(y, return_counts=True)}")

# Split into train/test
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

print(f"\nTraining on {X_train.shape[0]} samples, testing on {X_test.shape[0]} samples...")

# Train MLP classifier
clf = MLPClassifier(
    hidden_layer_sizes=(256, 128, 64),
    activation='relu',
    solver='adam',
    max_iter=50,
    batch_size=32,
    random_state=42,
    verbose=True
)

clf.fit(X_train, y_train)

# Evaluate
train_acc = accuracy_score(y_train, clf.predict(X_train))
test_acc = accuracy_score(y_test, clf.predict(X_test))

print(f"\nTrain Accuracy: {train_acc:.4f}")
print(f"Test Accuracy: {test_acc:.4f}")
print("\nClassification Report:")
print(classification_report(y_test, clf.predict(X_test), target_names=['Normal', 'Pneumonia']))

# Save model
joblib.dump(clf, 'models/fallback_model.pkl')
print("\nModel saved to models/fallback_model.pkl")
print(f"Model expects {X_train.shape[1]} features as input.")
