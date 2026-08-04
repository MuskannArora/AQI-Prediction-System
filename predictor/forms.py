from django import forms

class AQIPredictionForm(forms.Form):
    # Features required: 'PM2.5', 'PM10', 'NO', 'NO2', 'NH3', 'CO', 'SO2', 'O3', 'Month'
    
    pm25 = forms.FloatField(
        label='PM2.5', 
        required=False,
        widget=forms.NumberInput(attrs={'step': 'any'})
    )
    pm10 = forms.FloatField(
        label='PM10', 
        required=False,
        widget=forms.NumberInput(attrs={'step': 'any'})
    )
    no = forms.FloatField(
        label='NO', 
        required=False,
        widget=forms.NumberInput(attrs={'step': 'any'})
    )
    no2 = forms.FloatField(
        label='NO2', 
        required=False,
        widget=forms.NumberInput(attrs={'step': 'any'})
    )
    nh3 = forms.FloatField(
        label='NH3', 
        required=False,
        widget=forms.NumberInput(attrs={'step': 'any'})
    )
    co = forms.FloatField(
        label='CO', 
        required=False,
        widget=forms.NumberInput(attrs={'step': 'any'})
    )
    so2 = forms.FloatField(
        label='SO2', 
        required=False,
        widget=forms.NumberInput(attrs={'step': 'any'})
    )
    o3 = forms.FloatField(
        label='O3', 
        required=False,
        widget=forms.NumberInput(attrs={'step': 'any'})
    )
    month = forms.IntegerField(
        label='Month (1-12)', 
        required=True, # Month is usually known and critical for seasonality
        min_value=1,
        max_value=12
    )

    def clean(self):
        cleaned_data = super().clean()
        
        # We can add custom validation logic here if needed.
        # Django automatically handles checking if inputs are valid numbers.
        # By setting required=False for most fields, we allow the ML service to fill missing values with medians!
        
        return cleaned_data
