from django.contrib import admin # type: ignore
from .models import UserProfile
from .models import TravelOption, Booking

# Register your models here.
@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone', 'address')
    search_fields = ('user__username', 'user__email', 'phone')


@admin.register(TravelOption)
class TravelOptionAdmin(admin.ModelAdmin):
    list_display = ("travel_id", "type", "source", "destination", "date_time", "price", "available_seats")
    list_filter = ("type", "source", "destination", "date_time")
    search_fields = ("source", "destination", "type")


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('id','user','travel_option','num_seats','total_price','status','booking_date')
    list_filter = ('status','travel_option__type')
    search_fields = ('user__username','travel_option__travel_id')