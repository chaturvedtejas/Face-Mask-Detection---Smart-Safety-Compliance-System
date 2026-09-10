import tensorflow as tf
from tensorflow.keras import layers

def get_data_augmentation_pipeline():
    """Returns a Keras Sequential model for data augmentation."""
    data_augmentation = tf.keras.Sequential([
        layers.RandomFlip("horizontal"),
        layers.RandomRotation(0.1),
        layers.RandomZoom(0.1),
        layers.RandomContrast(0.1),
    ])
    return data_augmentation

if __name__ == "__main__":
    # Test pipeline
    augmentation = get_data_augmentation_pipeline()
    print("Data augmentation pipeline initialized using TensorFlow/Keras.")
