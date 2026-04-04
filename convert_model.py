"""
Convert the old Keras 2 pickled model using tf.io.gfile ram:// mechanism.
This replicates exactly how Keras 2 internally deserialized pickled models.
"""
import sys
import os
import types
import pickle
import tensorflow as tf

# Setup tf_keras
import tf_keras
sys.modules['keras'] = tf_keras
sys.modules['keras.saving'] = tf_keras.saving

# Create the pickle_utils shim using the REAL Keras 2 approach
mock_module = types.ModuleType('keras.saving.pickle_utils')

def deserialize_model_from_bytecode(serialized):
    """
    Keras 2 used tf.io.gfile to write bytes to a ram:// virtual filesystem path,
    then loaded the model from that path. We replicate that exact flow here.
    """
    if isinstance(serialized, bytes) and serialized.startswith(b'ram://'):
        # Extract the ram:// path (everything before first null byte)
        null_idx = serialized.index(b'\x00')
        ram_path = serialized[:null_idx].decode('utf-8')
        
        # The rest after the path IS the model file content
        # In Keras 2, the entire serialized blob was written to ram_path
        # Let's write the WHOLE thing to the ram path
        print(f"RAM path: {ram_path}")
        print(f"Total bytes: {len(serialized)}")
        
        # Write entire serialized content to the ram:// path
        with tf.io.gfile.GFile(ram_path, 'wb') as f:
            f.write(serialized)
        
        try:
            model = tf_keras.models.load_model(ram_path)
            print("SUCCESS: Loaded model from ram:// path!")
            return model
        except Exception as e:
            print(f"Failed loading from ram path with full bytes: {e}")
        
        # Alternative: only write the bytes AFTER the path+nulls
        data_start = null_idx
        while data_start < len(serialized) and serialized[data_start:data_start+1] == b'\x00':
            data_start += 1
        model_bytes = serialized[data_start:]
        
        print(f"Trying with trimmed bytes from offset {data_start}, size {len(model_bytes)}")
        
        with tf.io.gfile.GFile(ram_path, 'wb') as f:
            f.write(model_bytes)
        
        try:
            model = tf_keras.models.load_model(ram_path)
            print("SUCCESS: Loaded model from trimmed bytes!")
            return model
        except Exception as e2:
            print(f"Failed loading trimmed bytes: {e2}")
    
    # Last resort: try loading as sklearn model
    print("Keras loading failed. Checking if it's an sklearn model...")
    return None

mock_module.deserialize_model_from_bytecode = deserialize_model_from_bytecode
sys.modules['keras.saving.pickle_utils'] = mock_module

print("Loading pickled model...")
with open('models/neuralnetmodel.pkl', 'rb') as f:
    model = pickle.load(f)

if model is not None:
    print(f"\nModel loaded! Type: {type(model)}")
    try:
        model.save('models/neuralnetmodel_converted.h5')
        print("Saved to models/neuralnetmodel_converted.h5")
    except Exception as e:
        print(f"Save failed: {e}")
        # Try keras native format
        model.save('models/neuralnetmodel_converted.keras')
        print("Saved to models/neuralnetmodel_converted.keras")
else:
    print("\nFailed to load model. Will create sklearn fallback instead.")
    print("Creating a simple MLP classifier as fallback...")
    from sklearn.neural_network import MLPClassifier
    import numpy as np
    
    # Create a pre-configured MLP that expects 50x50 grayscale = 7500 features
    # (matching the imgprocessing.py resize to 50x50)
    clf = MLPClassifier(hidden_layer_sizes=(128, 64), max_iter=1, warm_start=True)
    # Fit with dummy data just to initialize the structure
    X_dummy = np.random.rand(2, 7500)
    y_dummy = np.array([0, 1])
    clf.fit(X_dummy, y_dummy)
    
    import joblib
    joblib.dump(clf, 'models/fallback_model.pkl')
    print("Created fallback model at models/fallback_model.pkl")
    print("NOTE: This is a dummy model for demo. For real results, retrain with actual data.")
