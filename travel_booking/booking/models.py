from django.db import models # type: ignore
from django.conf import settings # pyright: ignore[reportMissingModuleSource]
from django.utils import timezone # type: ignore
from decimal import Decimal

# Create your models here.
class UserProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    phone = models.CharField(max_length=20, blank=True)
    address = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return f"Profile: {self.user.username}"

class TravelOption(models.Model):
    TRAVEL_TYPES = [
        ("Flight", "Flight"),
        ("Train", "Train"),
        ("Bus", "Bus"),
    ]

    travel_id = models.AutoField(primary_key=True)  # auto increment unique ID
    type = models.CharField(max_length=10, choices=TRAVEL_TYPES)
    source = models.CharField(max_length=100)
    destination = models.CharField(max_length=100)
    date_time = models.DateTimeField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    available_seats = models.PositiveIntegerField()

    def __str__(self):
        return f"{self.type} from {self.source} to {self.destination} on {self.date_time.strftime('%Y-%m-%d %H:%M')}"
    

class Booking(models.Model):
    class Status(models.TextChoices):
        CONFIRMED = 'CONFIRMED', 'Confirmed'
        CANCELLED = 'CANCELLED', 'Cancelled'

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    travel_option = models.ForeignKey('booking.TravelOption', on_delete=models.CASCADE, related_name='bookings')
    num_seats = models.PositiveIntegerField()
    total_price = models.DecimalField(max_digits=12, decimal_places=2)
    booking_date = models.DateTimeField(default=timezone.now)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.CONFIRMED)

    def __str__(self):
        return f"Booking #{self.pk} by {self.user} for {self.travel_option}"

    @staticmethod
    def compute_total(price: Decimal, seats: int) -> Decimal:
        return price * seats