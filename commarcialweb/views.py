from django.http import HttpResponse
from django.shortcuts import render


def home(request):
    return render(request, 'home.html')

def login_view(request):
    return render(request, 'login.html')

def about(request): 
    return render(request, 'about.html')

def services(request):
    return render(request, 'services.html')

def contact(request):
    return render(request, 'contact.html')

def new_account(request):
    return render(request, 'new_account.html')

def pdashboard(request):
    return render(request, 'pdashboard.html')

def my_appointment(request):
    return render(request, 'my_appointment.html')

def new_appointment(request):
    return render(request, 'new_appointment.html')

def drdashbord(request):
    return render(request, 'drdashbord.html')

def requst(request):
    return render(request, 'requst.html')

def consult(request):
    return render(request, 'consult.html')