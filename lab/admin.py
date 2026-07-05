from django.contrib import admin
from .models import Patient, Sample, Test, Result

admin.site.register(Patient)
admin.site.register(Sample)
admin.site.register(Test)
admin.site.register(Result)