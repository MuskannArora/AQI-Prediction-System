import json

def create_notebook():
    notebook = {
        "cells": [],
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3"
            },
            "language_info": {
                "codemirror_mode": {
                    "name": "ipython",
                    "version": 3
                },
                "file_extension": ".py",
                "mimetype": "text/x-python",
                "name": "python",
                "nbconvert_exporter": "python",
                "pygments_lexer": "ipython3",
                "version": "3.11.4"
            }
        },
        "nbformat": 4,
        "nbformat_minor": 4
    }

    def add_markdown(source):
        notebook['cells'].append({
            "cell_type": "markdown",
            "metadata": {},
            "source": [line + "\n" for line in source.split('\n')]
        })

    def add_code(source):
        notebook['cells'].append({
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [line + "\n" for line in source.split('\n')]
        })

    # Cell 1
    add_markdown("""# AQI Prediction System
This notebook builds a Machine Learning model to predict Air Quality Index (AQI) based on historical pollutant data.

We are using the `city_day.csv` dataset, which contains daily pollution measurements from 26 Indian cities.""")

    # Cell 2
    add_code("""# Import pandas for data manipulation (reading CSVs, cleaning data)
import pandas as pd

# Import numpy for numerical operations
import numpy as np

# Import plotting libraries for visualization
import matplotlib.pyplot as plt
import seaborn as sns

# Import scikit-learn modules for Machine Learning
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score

# Import joblib and json for saving the model and preprocessing settings
import joblib
import json

# Ignore some warnings for cleaner output
import warnings
warnings.filterwarnings('ignore')""")

    # Cell 3
    add_markdown("""## 1. Load Data
First, we load the dataset from the CSV file into a pandas DataFrame. A DataFrame is like a spreadsheet inside Python.""")

    # Cell 4
    add_code("""# Load the dataset
df = pd.read_csv("city_day.csv")

# Display the shape of the dataset (rows, columns)
print(f"Dataset Shape: {df.shape[0]} rows and {df.shape[1]} columns")

# Show the first 5 rows to understand the structure
df.head()""")

    # Cell 5
    add_markdown("""## 2. Initial Data Exploration
Let's see how much missing data we have in each column. Missing data is common in real-world datasets, especially with environmental sensors that might go offline or malfunction.""")

    # Cell 6
    add_code("""# Calculate the percentage of missing values for each column
missing_percentages = (df.isnull().sum() / len(df)) * 100

# Filter to show only columns that actually have missing values, sorted highest to lowest
missing_percentages = missing_percentages[missing_percentages > 0].sort_values(ascending=False)

print("Percentage of missing values per column:")
print(missing_percentages)

# Visualize the missing data
plt.figure(figsize=(10, 6))
sns.barplot(x=missing_percentages.values, y=missing_percentages.index, palette="viridis")
plt.title("Missing Data Percentage by Column")
plt.xlabel("Percentage Missing (%)")
plt.ylabel("Columns")
plt.show()""")

    # Cell 7
    add_markdown("""## 3. Data Cleaning
Based on the exploration, we need to clean the data:
1. **Drop columns** like `Xylene`, `Toluene`, `Benzene` (too much missing data, not in India's AQI formula).
2. **Drop `NOx`** because it's just NO + NO2 combined. Keeping it would confuse the model with redundant information.
3. **Drop `AQI_Bucket`** because it's derived from the target `AQI` (using it would be cheating, known as "data leakage").
4. **Extract `Month`** from `Date`. Air quality is highly seasonal (winters are more polluted than summers).""")

    # Cell 8
    add_code("""# Convert 'Date' column to proper datetime format
df['Date'] = pd.to_datetime(df['Date'], errors='coerce')

# Extract Month as a new feature to capture seasonal patterns
df['Month'] = df['Date'].dt.month

# List of features we WILL use for predicting AQI
features = ['PM2.5', 'PM10', 'NO', 'NO2', 'NH3', 'CO', 'SO2', 'O3', 'Month']

# Target column we want to predict
target = 'AQI'

# Create a new dataframe with only the columns we need
# We include 'features' + 'target'
df_clean = df[features + [target]].copy()

print(f"Cleaned dataset shape: {df_clean.shape}")
df_clean.head()""")

    # Cell 9
    add_markdown("""## 4. Handling Missing Values & Splitting Data
We must handle missing values carefully to avoid **data leakage** (accidentally using test data to help train the model).

**Steps:**
1. Drop any rows where the target `AQI` is missing (we can't train a model if we don't know the answer!).
2. Split the data into **Training set (80%)** and **Testing set (20%)**.
3. Calculate the **median** (middle value) for each feature *only from the training data*.
4. Fill the remaining missing values in both sets using those training medians.""")

    # Cell 10
    add_code("""# Step 1: Drop rows where the target AQI is missing
df_clean = df_clean.dropna(subset=[target]).copy()

# Step 2: Replace any infinite values with NaN (so they get filled later)
df_clean.replace([np.inf, -np.inf], np.nan, inplace=True)

# Separate inputs (X) and output (y)
X = df_clean[features]
y = df_clean[target]

# Split into Training (80%) and Testing (20%) sets
# random_state=42 ensures we get the exact same split every time we run this code
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

print(f"Training data size: {X_train.shape[0]} rows")
print(f"Testing data size: {X_test.shape[0]} rows")

# Step 3 & 4: Calculate training medians and fill missing values
# We save these medians in a dictionary so we can use them later in our Django app!
training_medians = {}

for col in features:
    # Calculate median from training data ONLY
    col_median = float(X_train[col].median())
    training_medians[col] = col_median
    
    # Fill missing values in training set
    X_train.loc[:, col] = X_train[col].fillna(col_median)
    
    # Fill missing values in testing set
    X_test.loc[:, col] = X_test[col].fillna(col_median)

print("\\nComputed Medians for Missing Value Imputation:")
for k, v in training_medians.items():
    print(f"  {k}: {v}")""")

    # Cell 11
    add_markdown("""## 5. Visualizing the Clean Data
Before training the model, let's see how the features relate to each other using a **Correlation Heatmap**.
- A value close to `1.0` means strong positive correlation (as one goes up, the other goes up).
- Look at the `AQI` row/column to see which pollutants have the strongest relationship with overall AQI.""")

    # Cell 12
    add_code("""# Combine X_train and y_train temporarily for correlation analysis
train_data = X_train.copy()
train_data['AQI'] = y_train

plt.figure(figsize=(10, 8))
# Calculate correlation matrix
corr_matrix = train_data.corr()

# Plot heatmap
sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', fmt=".2f", linewidths=0.5)
plt.title("Correlation Heatmap of Features and Target")
plt.tight_layout()
plt.show()""")

    # Cell 13
    add_markdown("""## 6. Train the Machine Learning Model
We will use a **Random Forest Regressor**. 

**Why Random Forest?**
Instead of trying to find one perfect rule to predict AQI, a Random Forest builds many "Decision Trees" (like 200 of them) and asks them all for a prediction. It then takes the average of all 200 predictions. This makes it highly accurate and resistant to overfitting. It also automatically handles non-linear relationships, which is perfect since the AQI formula is non-linear.""")

    # Cell 14
    add_code("""# Initialize the Random Forest model
# n_estimators=200: Use 200 trees
# max_depth=15: Limit tree depth to prevent overfitting
# random_state=42: Ensure reproducible results
rf_model = RandomForestRegressor(
    n_estimators=200, 
    max_depth=15, 
    min_samples_split=5,
    min_samples_leaf=2,
    random_state=42,
    n_jobs=-1 # Use all CPU cores for faster training
)

# Train (fit) the model on the training data
print("Training the Random Forest model... (This may take a minute)")
rf_model.fit(X_train, y_train)
print("Training complete!")""")

    # Cell 15
    add_markdown("""## 7. Evaluate the Model (REAL Metrics)
Now we test the model on the 20% unseen data (`X_test`) and compare its predictions against the actual answers (`y_test`).

We use 3 evaluation metrics:
1. **R² Score**: How much of the AQI variation does our model explain? (1.0 is perfect, 0 is terrible)
2. **RMSE (Root Mean Squared Error)**: What is the average error? (It punishes very wrong predictions more heavily)
3. **MAE (Mean Absolute Error)**: What is the typical error? (Just the raw average of all mistakes)""")

    # Cell 16
    add_code("""# Use the trained model to make predictions on the test set
y_pred = rf_model.predict(X_test)

# Calculate metrics
r2 = r2_score(y_test, y_pred)
rmse = np.sqrt(mean_squared_error(y_test, y_pred))
mae = mean_absolute_error(y_test, y_pred)

print(f"--- Model Performance on Test Data ---")
print(f"R² Score: {r2:.4f} (Closer to 1.0 is better)")
print(f"RMSE:     {rmse:.2f} AQI points")
print(f"MAE:      {mae:.2f} AQI points")

# Let's visualize Actual vs Predicted values
plt.figure(figsize=(8, 6))
plt.scatter(y_test, y_pred, alpha=0.3, color='blue')
# Draw a perfect prediction line (y = x)
plt.plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], 'r--', lw=2)
plt.xlabel("Actual AQI")
plt.ylabel("Predicted AQI")
plt.title("Actual vs Predicted AQI")
plt.tight_layout()
plt.show()""")

    # Cell 17
    add_markdown("""## 8. Feature Importance
Which pollutants are the most important for predicting AQI? Random Forests calculate this automatically during training.""")

    # Cell 18
    add_code("""# Extract feature importances from the trained model
importances = rf_model.feature_importances_

# Create a DataFrame to make sorting easier
feat_imp = pd.DataFrame({
    'Feature': features,
    'Importance': importances
}).sort_values(by='Importance', ascending=False)

# Plot the feature importances
plt.figure(figsize=(10, 5))
sns.barplot(x='Importance', y='Feature', data=feat_imp, palette='viridis')
plt.title("Feature Importance in Random Forest Model")
plt.xlabel("Relative Importance")
plt.ylabel("Feature")
plt.tight_layout()
plt.show()""")

    # Cell 19
    add_markdown("""## 9. Save the Model and Preprocessing Settings
To use this model in our Django web application later, we need to save three things:
1. The trained model itself (`trained_model.pkl`)
2. The exact list of features the model expects (`feature_names.json`)
3. The training medians we calculated earlier, so we can fill in missing user inputs (`preprocessing_params.pkl`)""")

    # Cell 20
    add_code("""# 1. Save the model using joblib (recommended for scikit-learn)
joblib.dump(rf_model, "trained_model.pkl")
print("Model saved as 'trained_model.pkl'")

# 2. Save the feature names exactly as ordered
with open("feature_names.json", "w") as f:
    json.dump(features, f)
print("Feature names saved as 'feature_names.json'")

# 3. Save the preprocessing parameters (our medians)
joblib.dump(training_medians, "preprocessing_params.pkl")
print("Preprocessing parameters saved as 'preprocessing_params.pkl'")""")

    # Cell 21
    add_markdown("""## 10. Test with a Reusable Function (For Django Integration)
Let's create a single function that mimics exactly what our Django app will do when a user submits a form. It will load the saved model and parameters, clean the input, and return a prediction.""")

    # Cell 22
    add_code("""def predict_aqi(input_data_dict):
    \"\"\"
    Accept new input values, perform preprocessing and return the predicted AQI.
    This function will later be used in the Django application.
    
    Args:
        input_data_dict (dict): A dictionary with keys as feature names and values as the sensor readings.
                                If a reading is missing, the value should be None or np.nan.
    Returns:
        float: The predicted AQI.
    \"\"\"
    # 1. Load saved artifacts
    loaded_model = joblib.load("trained_model.pkl")
    with open("feature_names.json", "r") as f:
        loaded_features = json.load(f)
    loaded_medians = joblib.load("preprocessing_params.pkl")
    
    # 2. Prepare the input array in the correct order
    processed_input = []
    
    for feature in loaded_features:
        # Get value from input, default to NaN if not provided
        val = input_data_dict.get(feature, np.nan)
        
        # If value is missing (None or NaN), fill it with the saved training median
        if val is None or pd.isna(val):
            val = loaded_medians[feature]
            
        processed_input.append(val)
        
    # Convert to 2D numpy array (1 row, N columns) as expected by scikit-learn
    X_new = np.array([processed_input])
    
    # 3. Make prediction
    prediction = loaded_model.predict(X_new)[0]
    
    return round(prediction, 2)

# --- Let's test the function ---
# Example 1: Providing all values (a very polluted winter day in Delhi)
test_input_1 = {
    'PM2.5': 350.5,
    'PM10': 420.2,
    'NO': 45.1,
    'NO2': 85.6,
    'NH3': 30.2,
    'CO': 2.5,
    'SO2': 15.3,
    'O3': 40.1,
    'Month': 11  # November
}
print(f"Test 1 Predicted AQI: {predict_aqi(test_input_1)}")

# Example 2: Simulating missing values (a clean summer day, but PM10 and NH3 sensors are broken)
test_input_2 = {
    'PM2.5': 25.1,
    'PM10': None,  # Missing! Will use median
    'NO': 10.1,
    'NO2': 20.2,
    'NH3': None,   # Missing! Will use median
    'CO': 0.8,
    'SO2': 5.1,
    'O3': 30.5,
    'Month': 7    # July
}
print(f"Test 2 Predicted AQI: {predict_aqi(test_input_2)}")""")

    with open('model.ipynb', 'w', encoding='utf-8') as f:
        json.dump(notebook, f, indent=1)

if __name__ == '__main__':
    create_notebook()
