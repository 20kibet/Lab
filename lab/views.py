from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.utils import timezone
from .models import Patient, Sample, Test, Result
from .forms import SampleForm, PatientForm, ResultForm, UserRegistrationForm, LoginForm


def is_lab_staff(user):
    """Check if user is in Lab Staff group or is superuser."""
    return user.groups.filter(name='Lab Staff').exists() or user.is_superuser


def login_view(request):
    """Login view for both Lab Staff and Patients."""
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            user = authenticate(request, username=form.cleaned_data['username'], password=form.cleaned_data['password'])
            if user:
                login(request, user)
                return redirect('dashboard' if is_lab_staff(user) else 'patient_dashboard')
            form.add_error(None, 'Invalid username or password')
    else:
        form = LoginForm()
    return render(request, 'lab/login.html', {'form': form})


def logout_view(request):
    """Logout user."""
    logout(request)
    return redirect('login')


def register_view(request):
    """Patient registration."""
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            Patient.objects.create(user=user, name=f"{user.first_name} {user.last_name}", email=user.email)
            login(request, user)
            return redirect('patient_dashboard')
    else:
        form = UserRegistrationForm()
    return render(request, 'lab/register.html', {'form': form})


@login_required
def dashboard(request):
    """Lab Staff dashboard."""
    if not is_lab_staff(request.user):
        return redirect('patient_dashboard')
    context = {
        'total_samples': Sample.objects.count(),
        'pending': Sample.objects.filter(status='collected').count(),
        'testing': Sample.objects.filter(status='testing').count(),
        'complete': Sample.objects.filter(status='complete').count(),
        'samples': Sample.objects.all()[:10]
    }
    return render(request, 'lab/dashboard.html', context)


@login_required
def patient_dashboard(request):
    """Patient dashboard - only their own results."""
    try:
        patient = Patient.objects.get(user=request.user)
        samples = Sample.objects.filter(patient=patient)
    except Patient.DoesNotExist:
        return render(request, 'lab/patient_dashboard.html', {'samples': [], 'patient': None})
    context = {'patient': patient, 'samples': samples, 'complete_samples': samples.filter(status='complete').count()}
    return render(request, 'lab/patient_dashboard.html', context)


@login_required
@user_passes_test(is_lab_staff)
def admin_dashboard(request):
    """Lab Admin Dashboard."""
    context = {
        'total_patients': Patient.objects.count(),
        'total_tests': Test.objects.count(),
        'total_samples': Sample.objects.count(),
        'recent_patients': Patient.objects.all()[:5],
        'recent_tests': Test.objects.all()[:5],
    }
    return render(request, 'lab/admin_dashboard.html', context)


@login_required
@user_passes_test(is_lab_staff)
def sample_list(request):
    """List all samples."""
    return render(request, 'lab/sample_list.html', {'samples': Sample.objects.all()})


@login_required
def sample_detail(request, pk):
    """View sample details."""
    sample = get_object_or_404(Sample, pk=pk)
    if not is_lab_staff(request.user):
        try:
            patient = Patient.objects.get(user=request.user)
            if sample.patient != patient:
                return redirect('patient_dashboard')
        except Patient.DoesNotExist:
            return redirect('patient_dashboard')
    return render(request, 'lab/sample_detail.html', {'sample': sample, 'results': sample.results.all()})


@login_required
@user_passes_test(is_lab_staff)
def sample_create(request):
    """Create new sample."""
    if request.method == 'POST':
        form = SampleForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('sample_list')
    else:
        form = SampleForm()
    return render(request, 'lab/sample_form.html', {'form': form})


@login_required
@user_passes_test(is_lab_staff)
def result_create(request, pk):
    """Add result to sample."""
    sample = get_object_or_404(Sample, pk=pk)
    if request.method == 'POST':
        form = ResultForm(request.POST)
        if form.is_valid():
            result = form.save(commit=False)
            result.sample = sample
            result.save()
            return redirect('sample_detail', pk=sample.id)
    else:
        form = ResultForm()
    return render(request, 'lab/result_form.html', {'form': form, 'sample': sample})


@login_required
def sample_report(request, pk):
    """Generate print-friendly report."""
    sample = get_object_or_404(Sample, pk=pk)
    if not is_lab_staff(request.user):
        try:
            patient = Patient.objects.get(user=request.user)
            if sample.patient != patient:
                return redirect('patient_dashboard')
        except Patient.DoesNotExist:
            return redirect('patient_dashboard')
    context = {'sample': sample, 'results': sample.results.all(), 'now': timezone.now()}
    return render(request, 'lab/report_print.html', context)


@login_required
@user_passes_test(is_lab_staff)
def patient_list(request):
    """List all patients."""
    return render(request, 'lab/patient_list.html', {'patients': Patient.objects.all()})


@login_required
@user_passes_test(is_lab_staff)
def patient_create(request):
    """Create new patient."""
    if request.method == 'POST':
        form = PatientForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('patient_list')
    else:
        form = PatientForm()
    return render(request, 'lab/patient_form.html', {'form': form})


@login_required
@user_passes_test(is_lab_staff)
def patient_edit(request, pk):
    """Edit patient."""
    patient = get_object_or_404(Patient, pk=pk)
    if request.method == 'POST':
        form = PatientForm(request.POST, instance=patient)
        if form.is_valid():
            form.save()
            return redirect('patient_list')
    else:
        form = PatientForm(instance=patient)
    return render(request, 'lab/patient_form.html', {'form': form, 'editing': True})


@login_required
@user_passes_test(is_lab_staff)
def patient_delete(request, pk):
    """Delete patient."""
    patient = get_object_or_404(Patient, pk=pk)
    if request.method == 'POST':
        patient.delete()
        return redirect('patient_list')
    return render(request, 'lab/confirm_delete.html', {'object': patient, 'object_type': 'Patient'})


@login_required
@user_passes_test(is_lab_staff)
def test_list(request):
    """List all tests."""
    return render(request, 'lab/test_list.html', {'tests': Test.objects.all()})


@login_required
@user_passes_test(is_lab_staff)
def test_create(request):
    """Create new test."""
    from .forms import TestForm
    if request.method == 'POST':
        form = TestForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('test_list')
    else:
        form = TestForm()
    return render(request, 'lab/test_form.html', {'form': form})


@login_required
@user_passes_test(is_lab_staff)
def test_edit(request, pk):
    """Edit test."""
    from .forms import TestForm
    test = get_object_or_404(Test, pk=pk)
    if request.method == 'POST':
        form = TestForm(request.POST, instance=test)
        if form.is_valid():
            form.save()
            return redirect('test_list')
    else:
        form = TestForm(instance=test)
    return render(request, 'lab/test_form.html', {'form': form, 'editing': True})


@login_required
@user_passes_test(is_lab_staff)
def test_delete(request, pk):
    """Delete test."""
    test = get_object_or_404(Test, pk=pk)
    if request.method == 'POST':
        test.delete()
        return redirect('test_list')
    return render(request, 'lab/confirm_delete.html', {'object': test, 'object_type': 'Test'})