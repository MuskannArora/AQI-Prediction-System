# AQI Prediction System

A robust, full-stack Machine Learning application built with Django and scikit-learn to predict the Air Quality Index (AQI). The system includes real-time telemetry via Open-Meteo, an interactive Chart.js dashboard, and group-specific health guidance.

## Features
- **Machine Learning Prediction**: Uses a Random Forest Regressor trained on 29,000+ records from 26 Indian cities to predict AQI from pollutant inputs.
- **Live AQI Dashboard**: Search any city worldwide to get real-time AQI, weather (temperature, humidity, wind), and a 24-hour forecast using the free Open-Meteo API.
- **Interactive Visualizations**: View pollutant breakdowns and AQI trends using Chart.js.
- **Actionable Health Advice**: Get tailored health recommendations for children, adults, the elderly, and asthma patients based on the AQI severity.
- **Responsive Modern UI**: Built with Bootstrap 5, featuring a sleek dark theme, dynamic color-coding, and loading states.

## Tech Stack
- **Backend**: Python 3, Django 5
- **Machine Learning**: scikit-learn, pandas, numpy
- **Frontend**: HTML5, Bootstrap 5, Chart.js, Vanilla CSS
- **APIs**: Open-Meteo (Geocoding, Air Quality, Weather)

## Installation

1. Clone the repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Apply Django migrations:
   ```bash
   python manage.py migrate
   ```
4. Start the development server:
   ```bash
   python manage.py runserver
   ```
5. Open your browser and navigate to `http://127.0.0.1:8000/`

## Project Structure
The project strictly follows Separation of Concerns:
- `predictor/ml_service.py`: Encapsulates all model loading, imputation, and prediction logic.
- `predictor/api_service.py`: Handles all external API requests, caching, and error handling.
- `predictor/views.py`: Django views that delegate to the services and render templates.
- `predictor/utils.py`: Helper functions for AQI categories and health advice.
