from django.db import models
from django.contrib.auth.models import User

class Patient(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    name = models.CharField(max_length=100)
    patient_id = models.CharField(max_length=20, unique=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=15, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.patient_id})"

class Sample(models.Model):
    STATUS_CHOICES = [
        ('collected', 'Collected'),
        ('testing', 'Testing'),
        ('complete', 'Complete'),
    ]
    
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    sample_type = models.CharField(max_length=50)
    collection_date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='collected')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Sample {self.id} - {self.patient.name}"

class Test(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

class Result(models.Model):
    sample = models.ForeignKey(Sample, on_delete=models.CASCADE, related_name='results')
    test = models.ForeignKey(Test, on_delete=models.CASCADE)
    value = models.CharField(max_length=100)
    unit = models.CharField(max_length=50, blank=True)
    reference_range = models.CharField(max_length=100, blank=True)
    recorded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.test.name}: {self.value}"