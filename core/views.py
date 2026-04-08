from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import CustomUser, PatientProfile, DoctorProfile

def home(request):
    return render(request, 'home.html')

def login_view(request):
    if request.user.is_authenticated:
        logout(request)

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        # In Django's default model, username is required. We told users "Username or Email".
        # Let's try matching username first, if not, try email.
        user = authenticate(request, username=username, password=password)
        
        if user is None:
            # Try to fetch user by email
            try:
                u = CustomUser.objects.get(email=username)
                user = authenticate(request, username=u.username, password=password)
            except CustomUser.DoesNotExist:
                pass
            
        if user is not None:
            login(request, user)
            if user.is_doctor:
                return redirect('drdashbord')
            else:
                return redirect('pdashboard')
        else:
            messages.error(request, 'Invalid username or password.')
            return redirect('login')

    return render(request, 'login.html')

def logout_user(request):
    logout(request)
    return redirect('home')

def new_account(request):
    if request.user.is_authenticated:
        logout(request)

    if request.method == 'POST':
        fullname = request.POST.get('fullname')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        user_type = request.POST.get('user_type')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        if password != confirm_password:
            messages.error(request, 'Passwords do not match.')
            return redirect('new_account')
        
        # Check if username exists (we use fullname as username for simplicity)
        username = fullname.strip()
        if CustomUser.objects.filter(username=username).exists():
            messages.error(request, 'A user with this name already exists. Try adding some numbers.')
            return redirect('new_account')

        if CustomUser.objects.filter(email=email).exists():
            messages.error(request, 'Email already in use.')
            return redirect('new_account')

        user = CustomUser.objects.create_user(username=username, email=email, password=password)
        
        if user_type == 'doctor':
            user.is_doctor = True
            user.save()
            DoctorProfile.objects.create(user=user, phone_number=phone)
        else:
            user.is_patient = True
            user.save()
            PatientProfile.objects.create(user=user, phone_number=phone, address=address)
        
        login(request, user)
        messages.success(request, 'Account created successfully!')
        if user.is_doctor:
            return redirect('drdashbord')
        else:
            return redirect('pdashboard')

    return render(request, 'new_account.html')

def about(request): 
    return render(request, 'about.html')

def services(request):
    return render(request, 'services.html')

def contact(request):
    return render(request, 'contact.html')

from .models import CustomUser, PatientProfile, DoctorProfile, Appointment
from django.core.mail import send_mail
from django.conf import settings

@login_required(login_url='login')
def pdashboard(request):
    appointments = Appointment.objects.filter(patient=request.user).order_by('-date')
    return render(request, 'pdashboard.html', {'appointments': appointments})

@login_required(login_url='login')
def my_appointment(request):
    return render(request, 'my_appointment.html')

@login_required(login_url='login')
def new_appointment(request):
    if request.method == 'POST':
        doctor_id = request.POST.get('doctor_id')
        date = request.POST.get('date')
        time = request.POST.get('time')
        reason = request.POST.get('reason')
        try:
            doctor = CustomUser.objects.get(id=doctor_id, is_doctor=True)
            Appointment.objects.create(
                patient=request.user,
                doctor=doctor,
                date=date,
                time=time,
                reason=reason
            )
            messages.success(request, 'Appointment booked successfully!')
            send_mail(
                subject='Appointment Confirmation - Shivaneri Hospital',
                message=f'Dear {request.user.username},\n\nYour appointment with Dr. {doctor.username} on {date} at {time} has been registered and is pending doctor confirmation.\n\nThank you,\nShivaneri Hospital',
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[request.user.email],
                fail_silently=True,
            )
            return redirect('pdashboard')
        except CustomUser.DoesNotExist:
            messages.error(request, 'Selected doctor is invalid.')

    doctors = CustomUser.objects.filter(is_doctor=True)
    return render(request, 'new_appointment.html', {'doctors': doctors})

from django.utils import timezone
from django.shortcuts import get_object_or_404

@login_required(login_url='login')
def drdashbord(request):
    appointments = Appointment.objects.filter(doctor=request.user).order_by('date')
    today = timezone.localtime().date()
    today_count = appointments.filter(date=today).count()
    total_patients = appointments.values('patient').distinct().count()
    pending_count = appointments.filter(status='Pending').count()
    completed_count = appointments.filter(status='Completed').count()

    context = {
        'appointments': appointments,
        'today_count': today_count,
        'total_patients': total_patients,
        'pending_count': pending_count,
        'completed_count': completed_count,
    }
    return render(request, 'drdashbord.html', context)

@login_required(login_url='login')
def update_appointment_status(request, id, status):
    if request.method == 'POST':
        appt = get_object_or_404(Appointment, id=id)
        # Verify permission
        if request.user == appt.patient or request.user == appt.doctor:
            appt.status = status
            appt.save()
            send_mail(
                subject=f'Appointment Status: {status} - Shivaneri Hospital',
                message=f'Dear {appt.patient.username},\n\nYour appointment with Dr. {appt.doctor.username} on {appt.date} is now marked as {status}.\n\nThank you,\nShivaneri Hospital',
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[appt.patient.email],
                fail_silently=True,
            )
            messages.success(request, f'Appointment status updated to {status}.')
        else:
            messages.error(request, 'Unauthorized action.')
            
    if request.user.is_doctor:
        return redirect('drdashbord')
    return redirect('pdashboard')

@login_required(login_url='login')
def requst(request):
    return render(request, 'requst.html')

def consult(request):
    return render(request, 'consult.html')

from django.http import JsonResponse
import json

@login_required(login_url='login')
def ai_chat(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            user_message = data.get('message', '').lower()
            
            # Simulated AI logic
            bot_reply = "I am a virtual health assistant. Please consult your doctor for medical advice. "
            if 'headache' in user_message:
                bot_reply += "For a headache, stay hydrated and rest in a quiet room."
            elif 'fever' in user_message:
                bot_reply += "If you have a fever, monitor your temperature and drink plenty of fluids."
            else:
                bot_reply += "I noted your symptoms. Please book an appointment if it feels severe."

            return JsonResponse({'reply': bot_reply})
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    return JsonResponse({'error': 'Invalid method'}, status=405)
