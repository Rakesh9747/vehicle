from django import forms
from .models import Service
from django.contrib.auth.models import User


from .models import Service, ServiceType

class ServiceForm(forms.ModelForm):
    service_type = forms.ModelChoiceField(
        queryset=ServiceType.objects.all(),
        empty_label="-- Select a Service --",
        widget=forms.Select(attrs={'required': True})
    )

    date = forms.DateTimeField(
        widget=forms.DateTimeInput(attrs={'type': 'datetime-local'})
    )

    class Meta:
        model = Service
        fields = ['vehicle_number', 'service_type', 'date']


from django import forms
from .models import ServiceType

class ServiceTypeForm(forms.ModelForm):
    class Meta:
        model = ServiceType
        fields = ["name", "cost", "description", "photo"]
