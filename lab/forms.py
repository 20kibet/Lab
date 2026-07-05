from django import forms
from django.contrib.auth.models import User
from .models import Patient, Sample, Result, Test

class PatientForm(forms.ModelForm):
    class Meta:
        model = Patient
        fields = ['name', 'patient_id', 'email', 'phone']
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'Full name'}),
            'patient_id': forms.TextInput(attrs={'placeholder': 'e.g., P001'}),
            'email': forms.EmailInput(attrs={'placeholder': 'Email (optional)'}),
            'phone': forms.TextInput(attrs={'placeholder': 'Phone (optional)'}),
        }

class SampleForm(forms.ModelForm):
    class Meta:
        model = Sample
        fields = ['patient', 'sample_type', 'collection_date', 'status']

class ResultForm(forms.ModelForm):
    class Meta:
        model = Result
        fields = ['test', 'value', 'unit', 'reference_range']
        widgets = {
            'value': forms.TextInput(attrs={'placeholder': 'e.g., 120, Positive'}),
            'unit': forms.TextInput(attrs={'placeholder': 'e.g., mg/dL'}),
            'reference_range': forms.TextInput(attrs={'placeholder': 'e.g., 0-5.5'}),
        }

class UserRegistrationForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)
    password_confirm = forms.CharField(widget=forms.PasswordInput, label='Confirm Password')

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name']
        widgets = {
            'username': forms.TextInput(attrs={'placeholder': 'Username'}),
            'email': forms.EmailInput(attrs={'placeholder': 'Email'}),
            'first_name': forms.TextInput(attrs={'placeholder': 'First Name'}),
            'last_name': forms.TextInput(attrs={'placeholder': 'Last Name'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        password_confirm = cleaned_data.get('password_confirm')
        if password != password_confirm:
            raise forms.ValidationError("Passwords do not match!")
        return cleaned_data

class LoginForm(forms.Form):
    username = forms.CharField(widget=forms.TextInput(attrs={'placeholder': 'Username'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': 'Password'}))

class TestForm(forms.ModelForm):
    class Meta:
        model = Test
        fields = ['name', 'description']