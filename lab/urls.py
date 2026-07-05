from django.urls import path
from . import views

urlpatterns = [
    # Auth
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register_view, name='register'),
    
    # Dashboards
    path('', views.dashboard, name='dashboard'),
    path('patient-dashboard/', views.patient_dashboard, name='patient_dashboard'),
    path('admin/', views.admin_dashboard, name='admin_dashboard'),
    
    # Patients
    path('patients/', views.patient_list, name='patient_list'),
    path('patients/add/', views.patient_create, name='patient_create'),
    path('patients/<int:pk>/edit/', views.patient_edit, name='patient_edit'),
    path('patients/<int:pk>/delete/', views.patient_delete, name='patient_delete'),
    
    # Tests
    path('tests/', views.test_list, name='test_list'),
    path('tests/add/', views.test_create, name='test_create'),
    path('tests/<int:pk>/edit/', views.test_edit, name='test_edit'),
    path('tests/<int:pk>/delete/', views.test_delete, name='test_delete'),
    
    # Samples
    path('samples/', views.sample_list, name='sample_list'),
    path('samples/<int:pk>/', views.sample_detail, name='sample_detail'),
    path('samples/add/', views.sample_create, name='sample_create'),
    
    # Results
    path('samples/<int:pk>/result/add/', views.result_create, name='result_create'),
    
    # Reports
    path('samples/<int:pk>/report/', views.sample_report, name='sample_report'),
]