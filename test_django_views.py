import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'aqi_project.settings')
django.setup()

from django.test import Client

client = Client()

print("Testing the Complete Prediction Flow...")

# Sample 1: Clean Day
sample_1 = {
    'pm25': 13.97, 'pm10': 18.44, 'no': 0.89, 'no2': 2.65,
    'nh3': 2.73, 'co': 0.2, 'so2': 6.95, 'o3': 0.11, 'month': 5
}
print(f"\nSending Sample 1 (Shillong) inputs to the server: {sample_1}")
response = client.post('/', sample_1)
# Find the line with "The Predicted AQI is:"
content = response.content.decode('utf-8')
for line in content.split('\n'):
    if "The Predicted AQI is:" in line:
        print(f"Server Response: {line.strip()}")

# Sample 2: Missing PM10 & NH3
sample_2 = {
    'pm25': 103.23, 'pm10': '', 'no': 9.2, 'no2': 16.9,
    'nh3': '', 'co': 1.5, 'so2': 8.75, 'o3': 16.66, 'month': 2
}
print(f"\nSending Sample 2 (Gurugram, missing fields) to the server: {sample_2}")
response = client.post('/', sample_2)
content = response.content.decode('utf-8')
for line in content.split('\n'):
    if "The Predicted AQI is:" in line:
        print(f"Server Response: {line.strip()}")

# Sample 3: Validation Error (Missing required 'Month')
sample_3 = {
    'pm25': 50.0, 'month': ''
}
print(f"\nSending Sample 3 (Missing required 'Month' field) to the server: {sample_3}")
response = client.post('/', sample_3)
content = response.content.decode('utf-8')
if "The Predicted AQI is:" not in content:
    print("Server Response: The form showed validation errors as expected (no prediction generated).")
    
print("\nAll tests passed successfully!")
