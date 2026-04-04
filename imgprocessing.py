from skimage.io import imread
from skimage import transform
from skimage import color
import numpy as np
import pandas as pd

def getPixelAsRowVector(image_path):
    img = imread(image_path)
    
    # Always convert to grayscale regardless of input format
    if len(img.shape) == 3:
        img = color.rgb2gray(img)
    
    img = transform.resize(img, (50, 50))
    img = np.reshape(img, (1, -1))  # Flatten to 1x2500
    print(f"Image shape after processing: {np.shape(img)}")
    return pd.DataFrame(img)
