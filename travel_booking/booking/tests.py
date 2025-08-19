from django.test import TestCase # type: ignore
from django.contrib.auth.models import User # type: ignore
from django.utils import timezone # type: ignore
from decimal import Decimal
from .models import TravelOption, Booking

# Create your tests here.
class BookingFlowTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('alice', password='pass1234')
        self.travel = TravelOption.objects.create(
            type='Flight', source='DEL', destination='BOM',
            date_time=timezone.now(), price=Decimal('1000.00'), available_seats=3
        )

    def test_successful_booking_reduces_seats(self):
        self.client.login(username='alice', password='pass1234')
        resp = self.client.post(f"/travel/{self.travel.pk}/book/", {"num_seats": 2})
        # after booking, redirect to bookings page
        self.assertEqual(resp.status_code, 302)
        self.travel.refresh_from_db()
        self.assertEqual(self.travel.available_seats, 1)
        b = Booking.objects.get(user=self.user)
        self.assertEqual(b.total_price, Decimal('2000.00'))

    def test_prevents_oversell(self):
        self.client.login(username='alice', password='pass1234')
        resp = self.client.post(f"/travel/{self.travel.pk}/book/", {"num_seats": 5}, follow=True)
        self.travel.refresh_from_db()
        # no booking created and seats unchanged
        self.assertEqual(self.travel.available_seats, 3)
        self.assertEqual(Booking.objects.count(), 0)

    def test_cancel_returns_seats(self):
        self.client.login(username='alice', password='pass1234')
        # create booking
        self.client.post(f"/travel/{self.travel.pk}/book/", {"num_seats": 2})
        booking = Booking.objects.get(user=self.user)
        # cancel
        self.client.post(f"/booking/{booking.pk}/cancel/")
        booking.refresh_from_db()
        self.travel.refresh_from_db()
        self.assertEqual(booking.status, Booking.Status.CANCELLED)
        self.assertEqual(self.travel.available_seats, 3)