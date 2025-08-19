from django.urls import path # type: ignore
from . import views

app_name = 'booking'

urlpatterns = [
    path('register/', views.register, name='register'),
    path('profile/', views.profile, name='profile'),
    path('travels/', views.travel_list, name="travel_list"),
    path("travel/<int:pk>/", views.travel_detail, name="travel_detail"),
    path("travel/<int:pk>/book/", views.book_travel, name="book_travel"),
    path("bookings/", views.my_bookings, name="my_bookings"),
    path("booking/<int:pk>/cancel/", views.cancel_booking, name="cancel_booking"),

]
