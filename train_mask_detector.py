import tensorflow as tf
from tensorflow.keras.applications import MobileNetV3Small
from tensorflow.keras import layers, models
from data_augmentation import get_data_augmentation_pipeline
import os

# Hyperparameters
IMG_SIZE = (224, 224)
BATCH_SIZE = 32
EPOCHS = 15
NUM_CLASSES = 3 # Proper Mask, Improper Mask, No Mask

def build_model():
    """Builds and compiles the face mask detector model using MobileNetV3Small."""
    # Base model with pre-trained ImageNet weights
    base_model = MobileNetV3Small(input_shape=(*IMG_SIZE, 3), 
                                 include_top=False, 
                                 weights='imagenet')
    
    # Freeze the base model
    base_model.trainable = False
    
    # Data Augmentation
    data_augmentation = get_data_augmentation_pipeline()
    
    model = models.Sequential([
        layers.InputLayer(input_shape=(*IMG_SIZE, 3)),
        data_augmentation,
        base_model,
        layers.GlobalAveragePooling2D(),
        layers.Dropout(0.2),
        layers.Dense(NUM_CLASSES, activation='softmax')
    ])
    
    model.compile(optimizer='adam',
                  loss='sparse_categorical_crossentropy',
                  metrics=['accuracy'])
    
    return model

def train_model(train_dir='dataset/train', val_dir='dataset/val'):
    """Placeholder for the training loop. Assumes data is in directory structure."""
    if not os.path.exists(train_dir):
        print(f"Dataset directory {train_dir} not found. Please provide data to train.")
        # Dummy save for demonstration
        model = build_model()
        if not os.path.exists('models'): os.makedirs('models')
        model.save('models/mask_detector_tf.h5')
        print("Empty model saved to models/mask_detector_tf.h5 (demonstration purposes).")
        return

    # Loading datasets
    train_ds = tf.keras.utils.image_dataset_from_directory(
        train_dir, image_size=IMG_SIZE, batch_size=BATCH_SIZE)
    val_ds = tf.keras.utils.image_dataset_from_directory(
        val_dir, image_size=IMG_SIZE, batch_size=BATCH_SIZE)

    model = build_model()
    
    # Training
    model.fit(train_ds, validation_data=val_ds, epochs=EPOCHS)
    
    # Save model
    if not os.path.exists('models'): os.makedirs('models')
    model.save('models/mask_detector_tf.h5')
    print("Model saved to models/mask_detector_tf.h5")

if __name__ == "__main__":
    train_model()
