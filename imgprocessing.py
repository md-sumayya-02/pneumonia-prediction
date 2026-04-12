from skimage.io import imread
from skimage import transform
from skimage import color
import numpy as np
import pandas as pd

def getPixelAsRowVector(image_path):
    img = imread(image_path)
    
    # Always convert to grayscale
    if len(img.shape) == 3:
        img = color.rgb2gray(img)
    
    # Resize to 180x180 for higher accuracy model
    img = transform.resize(img, (180, 180))
    
    # Reshape for CNN input: (batch_size, height, width, channels)
    # Shape becomes (1, 180, 180, 1)
    img = np.reshape(img, (1, 180, 180, 1))
    
    # Normalization (ensure pixel values are float32 in range [0, 1])
    img = img.astype('float32')
    if img.max() > 1.0:
        img = img / 255.0
        
    print(f"Image shape after processing for CNN: {np.shape(img)}")
    return img
