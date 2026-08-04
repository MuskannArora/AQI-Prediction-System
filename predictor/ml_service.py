import os
import json
import joblib
import numpy as np
import pandas as pd
from django.conf import settings

class AQIPredictor:
    """
    A service class to handle loading the Machine Learning model and making predictions.
    This keeps the ML logic completely separate from the Django web views.
    """
    
    def __init__(self):
        # We use Django's BASE_DIR to reliably find the 'ml_models' folder
        # no matter where the server is started from.
        self.models_dir = os.path.join(settings.BASE_DIR, 'ml_models')
        
        # We initialize these as None so they can be loaded the first time they are needed.
        self._model = None
        self._feature_names = None
        self._preprocessing_params = None

    def _load_artifacts(self):
        """
        Loads the saved model and parameters from disk into memory.
        This only runs once to save time on future predictions.
        """
        if self._model is None:
            model_path = os.path.join(self.models_dir, 'trained_model.pkl')
            self._model = joblib.load(model_path)
            
        if self._feature_names is None:
            features_path = os.path.join(self.models_dir, 'feature_names.json')
            with open(features_path, 'r') as f:
                self._feature_names = json.load(f)
                
        if self._preprocessing_params is None:
            params_path = os.path.join(self.models_dir, 'preprocessing_params.pkl')
            self._preprocessing_params = joblib.load(params_path)

    def predict(self, input_data_dict):
        """
        Accepts user inputs, cleans them using saved parameters, and returns an AQI prediction.
        
        Args:
            input_data_dict (dict): A dictionary like {'PM2.5': 45.0, 'PM10': None, ...}
            
        Returns:
            float: The predicted AQI rounded to 2 decimal places.
        """
        # Ensure the model and parameters are loaded into memory
        self._load_artifacts()
        
        processed_input = []
        
        # Loop through the exact features the model expects, in the correct order
        for feature in self._feature_names:
            # Get the value from the user's input. If they didn't provide it, it defaults to NaN.
            val = input_data_dict.get(feature, np.nan)
            
            # Try to convert it to a float just in case it came in as a string
            try:
                val = float(val) if val is not None else np.nan
            except (ValueError, TypeError):
                val = np.nan
                
            # If the value is missing (NaN), fill it using the median we calculated during training
            if pd.isna(val):
                val = self._preprocessing_params[feature]
                
            processed_input.append(val)
            
        # The scikit-learn model expects a 2D array (a list of rows). 
        # Since we are predicting one row, we wrap it in an extra set of brackets.
        X_new = np.array([processed_input])
        
        # Run the prediction
        prediction = self._model.predict(X_new)[0]
        
        # Return the result rounded to 2 decimal places for better readability
        return round(prediction, 2)

# Create a single instance of the predictor that can be imported and reused anywhere in the app
aqi_predictor = AQIPredictor()
