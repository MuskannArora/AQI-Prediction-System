def get_aqi_category_and_recommendation(aqi_value):
    """
    Determines the AQI category and provides a health recommendation based on the AQI value.
    
    Args:
        aqi_value (float): The predicted AQI.
        
    Returns:
        tuple: (category, recommendation)
    """
    if aqi_value <= 50:
        return "Good", "Minimal impact. Air quality is considered satisfactory, and air pollution poses little or no risk."
    elif aqi_value <= 100:
        return "Satisfactory", "Minor breathing discomfort to sensitive people."
    elif aqi_value <= 200:
        return "Moderate", "Breathing discomfort to the people with lungs, asthma and heart diseases."
    elif aqi_value <= 300:
        return "Poor", "Breathing discomfort to most people on prolonged exposure."
    elif aqi_value <= 400:
        return "Very Poor", "Respiratory illness on prolonged exposure."
    else:
        return "Severe", "Affects healthy people and seriously impacts those with existing diseases."


def get_aqi_css_class(aqi_value):
    """
    Returns a CSS class suffix for color coding AQI results in templates.
    Maps to classes like .aqi-text-good, .aqi-border-poor, etc.
    """
    if aqi_value <= 50:
        return "good"
    elif aqi_value <= 100:
        return "satisfactory"
    elif aqi_value <= 200:
        return "moderate"
    elif aqi_value <= 300:
        return "poor"
    elif aqi_value <= 400:
        return "verypoor"
    else:
        return "severe"


def get_health_advice_by_group(aqi_value):
    """
    Returns health recommendations tailored for different population groups.
    """
    if aqi_value <= 50:
        return {
            "children": "Safe to play outdoors freely.",
            "adults": "No precautions needed. Enjoy outdoor activities.",
            "elderly": "Air quality is ideal. No health concerns.",
            "asthma": "Low risk. Carry inhaler as usual precaution.",
        }
    elif aqi_value <= 100:
        return {
            "children": "Outdoor play is fine. Watch for unusual coughing.",
            "adults": "Sensitive individuals may experience minor discomfort.",
            "elderly": "Generally safe. Avoid very strenuous outdoor exercise.",
            "asthma": "Mild risk. Keep reliever inhaler accessible.",
        }
    elif aqi_value <= 200:
        return {
            "children": "Reduce prolonged outdoor play. Keep windows closed.",
            "adults": "Avoid heavy outdoor exercise. Use masks if outdoors for long.",
            "elderly": "Stay indoors when possible. Use air purifiers if available.",
            "asthma": "Moderate risk. Avoid outdoor exertion. Monitor symptoms closely.",
        }
    elif aqi_value <= 300:
        return {
            "children": "Avoid outdoor activities. Keep indoors with filtered air.",
            "adults": "Limit all outdoor exposure. Wear N95 mask if going outside.",
            "elderly": "Stay indoors. Seek medical attention if breathing difficulty occurs.",
            "asthma": "High risk. Stay indoors. Keep emergency medication ready.",
        }
    elif aqi_value <= 400:
        return {
            "children": "Do not go outdoors. Schools should avoid outdoor activities.",
            "adults": "Avoid all outdoor activity. Use air purifiers indoors.",
            "elderly": "Remain indoors at all times. Consult doctor if symptoms arise.",
            "asthma": "Very high risk. Avoid any exposure. Have action plan ready.",
        }
    else:
        return {
            "children": "Health emergency. Keep children indoors with air filtration.",
            "adults": "Health emergency for everyone. Avoid all outdoor exposure.",
            "elderly": "Serious health threat. Seek medical guidance immediately.",
            "asthma": "Emergency level. Stay indoors. Seek medical help if symptoms worsen.",
        }
