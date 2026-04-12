import tensorflow as tf
from tensorflow.keras import layers, models, callbacks, regularizers
import os
import numpy as np

# Set parameters
IMG_SIZE = (180, 180)
BATCH_SIZE = 32
EPOCHS = 40  # Increased for deeper training

print(f"Setting up High-Accuracy pipeline ({IMG_SIZE} resolution)...")

# Load data
train_ds = tf.keras.utils.image_dataset_from_directory(
    'data/Images/train',
    image_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    color_mode='grayscale',
    label_mode='binary',
    shuffle=True
)

val_ds = tf.keras.utils.image_dataset_from_directory(
    'data/Images/val',
    image_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    color_mode='grayscale',
    label_mode='binary'
)

test_ds = tf.keras.utils.image_dataset_from_directory(
    'data/Images/test',
    image_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    color_mode='grayscale',
    label_mode='binary'
)

# Normalize pixel values to [0, 1]
normalization_layer = layers.Rescaling(1./255)
train_ds = train_ds.map(lambda x, y: (normalization_layer(x), y)).cache().prefetch(buffer_size=tf.data.AUTOTUNE)
val_ds = val_ds.map(lambda x, y: (normalization_layer(x), y)).cache().prefetch(buffer_size=tf.data.AUTOTUNE)
test_ds = test_ds.map(lambda x, y: (normalization_layer(x), y)).cache().prefetch(buffer_size=tf.data.AUTOTUNE)

# Advanced Data Augmentation
data_augmentation = models.Sequential([
    layers.RandomFlip("horizontal"),
    layers.RandomRotation(0.1),
    layers.RandomZoom(0.1),
    layers.RandomContrast(0.1),
])

print("Building High-Accuracy Custom CNN model...")
reg = regularizers.l2(0.0001)

model = models.Sequential([
    layers.Input(shape=(180, 180, 1)),
    data_augmentation,
    
    # Block 1
    layers.Conv2D(32, (3, 3), padding='same', activation='relu', kernel_regularizer=reg),
    layers.BatchNormalization(),
    layers.MaxPooling2D((2, 2)),
    
    # Block 2
    layers.Conv2D(64, (3, 3), padding='same', activation='relu', kernel_regularizer=reg),
    layers.BatchNormalization(),
    layers.MaxPooling2D((2, 2)),
    
    # Block 3
    layers.Conv2D(128, (3, 3), padding='same', activation='relu', kernel_regularizer=reg),
    layers.BatchNormalization(),
    layers.MaxPooling2D((2, 2)),
    
    # Block 4
    layers.Conv2D(256, (3, 3), padding='same', activation='relu', kernel_regularizer=reg),
    layers.BatchNormalization(),
    layers.MaxPooling2D((2, 2)),
    
    # Block 5
    layers.Conv2D(512, (3, 3), padding='same', activation='relu', kernel_regularizer=reg),
    layers.BatchNormalization(),
    layers.MaxPooling2D((2, 2)),
    
    # Global Average Pooling (Much better for overfitting than Flatten)
    layers.GlobalAveragePooling2D(),
    
    # Dense Layers
    layers.Dense(256, activation='relu'),
    layers.Dropout(0.5),
    layers.Dense(1, activation='sigmoid')
])

model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=0.0005),
    loss='binary_crossentropy',
    metrics=['accuracy']
)

model.summary()

# Callbacks
early_stopping = callbacks.EarlyStopping(
    monitor='val_loss',
    patience=8,  # Longer patience for deeper model
    restore_best_weights=True
)

lr_reduction = callbacks.ReduceLROnPlateau(
    monitor='val_loss',
    factor=0.2,
    patience=4,
    min_lr=1e-6
)

# Handle class imbalance
total = 1341 + 3875
weight_for_0 = (1 / 1341) * (total / 2.0)
weight_for_1 = (1 / 3875) * (total / 2.0)
class_weight = {0: weight_for_0, 1: weight_for_1}

print("\nStarting Training (GPU optimized)...")
history = model.fit(
    train_ds,
    validation_data=val_ds,
    epochs=EPOCHS,
    class_weight=class_weight,
    callbacks=[early_stopping, lr_reduction]
)

print("\nFinal evaluation on independent test set...")
test_loss, test_acc = model.evaluate(test_ds)
print(f"Final Test Accuracy: {test_acc:.4f}")

# Save the model
if not os.path.exists('models'):
    os.makedirs('models')

model.save('models/cnn_model.h5')
print("\nHigh-Accuracy Model saved to models/cnn_model.h5")
