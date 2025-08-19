"""
URL configuration for travel_booking project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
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
from django.contrib import admin # type: ignore
from django.urls import path, include # type: ignore
from django.contrib.auth import views as auth_views # type: ignore
from django.views.generic import RedirectView # type: ignore


urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("booking.urls")),  # include booking app urls

    # booking app
    path('booking/', include('booking.urls', namespace='booking')),

    # auth: login/logout using Django's built-in views
    path('accounts/login/', auth_views.LoginView.as_view(template_name='booking/login.html'), name='login'),
    path('accounts/logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),

    # optionally redirect root to booking/profile or travel list later
    path('', RedirectView.as_view(pattern_name='booking:profile', permanent=False)),
]
