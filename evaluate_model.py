import tensorflow as tf
from tensorflow.keras.models import load_model
import numpy as np
import os
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import classification_report, confusion_matrix

# Set parameters
IMG_SIZE = (180, 180)
BATCH_SIZE = 32

print("Loading optimized CNN model...")
if not os.path.exists('models/cnn_model.h5'):
    print("Error: models/cnn_model.h5 not found. Please run train_cnn.py first.")
    exit()

model = load_model('models/cnn_model.h5')

print("Preparing test dataset...")
test_ds = tf.keras.utils.image_dataset_from_directory(
    'data/Images/test',
    image_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    color_mode='grayscale',
    label_mode='binary',
    shuffle=False  # Important for confusion matrix
)

# Normalize
normalization_layer = tf.keras.layers.Rescaling(1./255)
test_ds = test_ds.map(lambda x, y: (normalization_layer(x), y))

# Get true labels and predictions
print("Generating predictions...")
y_true = []
y_pred_probs = []

for x, y in test_ds:
    y_true.extend(y.numpy())
    preds = model.predict(x, verbose=0)
    y_pred_probs.extend(preds)

y_true = np.array(y_true).flatten()
y_pred_probs = np.array(y_pred_probs).flatten()
y_pred = (y_pred_probs > 0.5).astype(int)

# 1. Classification Report
print("\n" + "="*30)
print("Classification Report")
print("="*30)
target_names = ['Normal', 'Pneumonia']
print(classification_report(y_true, y_pred, target_names=target_names))

# 2. Confusion Matrix
cm = confusion_matrix(y_true, y_pred)
plt.figure(figsize=(8, 6))
sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', xticklabels=target_names, yticklabels=target_names)
plt.xlabel('Predicted')
plt.ylabel('Actual')
plt.title('Confusion Matrix: Pneumonia Detection')
plt.savefig('models/evaluation_confusion_matrix.png')
print("\nConfusion Matrix saved to models/evaluation_confusion_matrix.png")

# 3. Clinical Metrics
tn, fp, fn, tp = cm.ravel()
sensitivity = tp / (tp + fn)
specificity = tn / (tn + fp)
accuracy = (tp + tn) / (tp + tn + fp + fn)

print("\n" + "="*30)
print("Clinical Performance Metrics")
print("="*30)
print(f"Accuracy:    {accuracy:.4f}")
print(f"Sensitivity (Recall): {sensitivity:.4f}  <-- Critical for medical diagnosis")
print(f"Specificity: {specificity:.4f}")
print("="*30)
