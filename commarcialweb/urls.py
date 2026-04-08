"""
URL configuration for commarcialweb project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import include, path
from core import views 


urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.home, name='home'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_user, name='logout'),
    path('about/', views.about, name='about'),
    path('services/', views.services, name='services'),
    path('contact/', views.contact, name='contact'),
    path('new_account/', views.new_account, name='new_account'),
    path('pdashboard/', views.pdashboard, name='pdashboard'),
    path('my_appointment/', views.my_appointment, name='my_appointment'),
    path('new_appointment/', views.new_appointment, name='new_appointment'),
    path('drdashbord/', views.drdashbord, name='drdashbord'),
    path('update_appointment_status/<int:id>/<str:status>/', views.update_appointment_status, name='update_appointment_status'),
    path('requst/', views.requst, name='requst'),
    path('consult/', views.consult, name='consult'),
    path('api/ai-chat/', views.ai_chat, name='ai_chat'),
]
