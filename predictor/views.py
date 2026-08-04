import json
from django.shortcuts import render
from .forms import AQIPredictionForm
from .ml_service import aqi_predictor
from .api_service import get_live_aqi, get_dashboard_aqi
from .utils import (
    get_aqi_category_and_recommendation,
    get_aqi_css_class,
    get_health_advice_by_group,
)

# Month choices for the dropdown in the form template
MONTH_CHOICES = [
    (1, 'January'), (2, 'February'), (3, 'March'),
    (4, 'April'), (5, 'May'), (6, 'June'),
    (7, 'July'), (8, 'August'), (9, 'September'),
    (10, 'October'), (11, 'November'), (12, 'December'),
]


def home(request):
    """Landing page."""
    return render(request, 'predictor/index.html')


def predict(request):
    """
    Handles the prediction form and processing.
    GET  → shows empty form
    POST → validates, runs ML model, shows result
    """
    if request.method == 'POST':
        form = AQIPredictionForm(request.POST)

        if form.is_valid():
            cd = form.cleaned_data

            # Map form field names to ML feature names
            ml_inputs = {
                'PM2.5': cd.get('pm25'),
                'PM10': cd.get('pm10'),
                'NO': cd.get('no'),
                'NO2': cd.get('no2'),
                'NH3': cd.get('nh3'),
                'CO': cd.get('co'),
                'SO2': cd.get('so2'),
                'O3': cd.get('o3'),
                'Month': cd.get('month'),
            }

            predicted_aqi = aqi_predictor.predict(ml_inputs)
            category, recommendation = get_aqi_category_and_recommendation(predicted_aqi)
            aqi_css_class = get_aqi_css_class(predicted_aqi)
            health_advice = get_health_advice_by_group(predicted_aqi)

            return render(request, 'predictor/result.html', {
                'predicted_aqi': predicted_aqi,
                'category': category,
                'recommendation': recommendation,
                'aqi_css_class': aqi_css_class,
                'health_advice': health_advice,
            })
    else:
        form = AQIPredictionForm()

    return render(request, 'predictor/home.html', {
        'form': form,
        'month_choices': MONTH_CHOICES,
    })


def current_aqi(request):
    """Handles the live AQI search and display page."""
    context = {}
    city_query = request.GET.get('city', '').strip()

    if city_query:
        api_data = get_live_aqi(city_query)

        if "error" in api_data:
            context["error"] = api_data["error"]
        else:
            aqi_val = api_data.get("aqi")
            if aqi_val is not None:
                category, recommendation = get_aqi_category_and_recommendation(aqi_val)
                api_data["category"] = category
                api_data["recommendation"] = recommendation
                api_data["css_class"] = get_aqi_css_class(aqi_val)

            context["live_data"] = api_data

        context["searched_city"] = city_query

    return render(request, 'predictor/current_aqi.html', context)


def dashboard(request):
    """
    AQI Dashboard with Chart.js charts and comprehensive data.
    Defaults to Delhi if no city is specified.
    """
    city_query = request.GET.get('city', '').strip() or 'Delhi'
    context = {"searched_city": city_query}

    api_data = get_dashboard_aqi(city_query)

    if "error" in api_data:
        context["error"] = api_data["error"]
    else:
        aqi_val = api_data.get("aqi")
        if aqi_val is not None:
            category, recommendation = get_aqi_category_and_recommendation(aqi_val)
            api_data["category"] = category
            api_data["recommendation"] = recommendation
            api_data["css_class"] = get_aqi_css_class(aqi_val)
            api_data["health_advice"] = get_health_advice_by_group(aqi_val)

        # Serialize chart data to JSON for Chart.js
        context["chart_labels_json"] = json.dumps(api_data.get("chart_labels", []))
        context["chart_aqi_json"] = json.dumps(api_data.get("chart_aqi", []))
        context["chart_pm25_json"] = json.dumps(api_data.get("chart_pm25", []))
        context["chart_pm10_json"] = json.dumps(api_data.get("chart_pm10", []))

        # Pollutant comparison data for bar chart
        pollutant_labels = ["PM2.5", "PM10", "CO", "NO2", "SO2", "O3"]
        pollutant_values = [
            api_data.get("pm25") or 0,
            api_data.get("pm10") or 0,
            api_data.get("co") or 0,
            api_data.get("no2") or 0,
            api_data.get("so2") or 0,
            api_data.get("o3") or 0,
        ]
        context["pollutant_labels_json"] = json.dumps(pollutant_labels)
        context["pollutant_values_json"] = json.dumps(pollutant_values)

        context["data"] = api_data

    return render(request, 'predictor/dashboard.html', context)


def about(request):
    """About page with project details and AQI scale."""
    return render(request, 'predictor/about.html')
