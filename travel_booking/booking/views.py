from django.shortcuts import render, redirect # type: ignore
from django.contrib import messages # type: ignore
from django.contrib.auth import login # type: ignore
from django.contrib.auth.decorators import login_required # type: ignore
from .forms import RegisterForm, ProfileForm
from .models import UserProfile
from .models import TravelOption, Booking
from django.db import transaction # type: ignore
from django.db.models import F # type: ignore
from django.shortcuts import get_object_or_404, redirect, render # type: ignore
from django.utils import timezone # type: ignore
from .forms import BookingForm

def register(request):
    """
    Show registration form and create a new user.
    Auto-login after successful registration.
    """
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            # user.profile will be available because of post_save signal
            login(request, user)  # log user in immediately
            messages.success(request, "Account created. Welcome!")
            return redirect('booking:profile')
    else:
        form = RegisterForm()
    return render(request, 'booking/register.html', {'form': form})

@login_required
def profile(request):
    """
    View & update user's profile.
    We edit only the profile fields. Optionally, you can also allow editing user's first/last/email.
    """
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        form = ProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully.")
            return redirect('booking:profile')
    else:
        form = ProfileForm(instance=profile)
    return render(request, 'booking/profile.html', {'form': form})

def travel_list(request):
    travel_options = TravelOption.objects.all()

    # Get filter values from GET request
    travel_type = request.GET.get("type")
    source = request.GET.get("source")
    destination = request.GET.get("destination")
    date = request.GET.get("date")

    # Apply filters if provided
    if travel_type and travel_type != "All":
        travel_options = travel_options.filter(type=travel_type)
    if source:
        travel_options = travel_options.filter(source__icontains=source)
    if destination:
        travel_options = travel_options.filter(destination__icontains=destination)
    if date:
        travel_options = travel_options.filter(date_time__date=date)

    context = {
        "travel_options": travel_options,
        "selected_type": travel_type,
        "selected_source": source,
        "selected_destination": destination,
        "selected_date": date,
    }
    return render(request, "booking/travel_list.html", context)


def travel_detail(request, pk):
    travel = get_object_or_404(TravelOption, pk=pk)
    form = BookingForm(travel_option=travel)
    return render(request, "booking/travel_detail.html", {"travel": travel, "form": form})

@login_required
def book_travel(request, pk):
    travel = get_object_or_404(TravelOption, pk=pk)

    if request.method != 'POST':
        return redirect('booking:travel_detail', pk=pk)

    form = BookingForm(request.POST, travel_option=travel)
    if not form.is_valid():
        return render(request, "booking/travel_detail.html", {"travel": travel, "form": form})

    seats = form.cleaned_data['num_seats']

    # Concurrency-safe booking:
    with transaction.atomic():
        # lock this travel row until transaction ends
        travel_locked = TravelOption.objects.select_for_update().get(pk=travel.pk)
        if travel_locked.available_seats < seats:
            messages.error(request, "Sorry — those seats were just taken. Try fewer seats.")
            return redirect('booking:travel_detail', pk=pk)

        # atomically decrement available seats
        TravelOption.objects.filter(pk=travel_locked.pk).update(available_seats=F('available_seats') - seats)

        total = Booking.compute_total(travel_locked.price, seats)
        booking = Booking.objects.create(
            user=request.user,
            travel_option=travel_locked,
            num_seats=seats,
            total_price=total,
            booking_date=timezone.now(),
            status=Booking.Status.CONFIRMED
        )

    messages.success(request, f"Booking confirmed — ID #{booking.pk}.")
    return redirect('booking:my_bookings')


@login_required
def my_bookings(request):
    qs = Booking.objects.filter(user=request.user).select_related('travel_option').order_by('-booking_date')
    current = qs.filter(status=Booking.Status.CONFIRMED)
    past = qs.filter(status=Booking.Status.CANCELLED)
    return render(request, "booking/my_bookings.html", {"current": current, "past": past})


@login_required
def cancel_booking(request, pk):
    booking = get_object_or_404(Booking, pk=pk, user=request.user)
    if booking.status == Booking.Status.CANCELLED:
        messages.info(request, "Booking already cancelled.")
        return redirect('booking:my_bookings')

    with transaction.atomic():
        # return seats
        TravelOption.objects.filter(pk=booking.travel_option_id).update(
            available_seats=F('available_seats') + booking.num_seats
        )
        booking.status = Booking.Status.CANCELLED
        booking.save(update_fields=['status'])

    messages.success(request, f"Booking #{booking.pk} cancelled and seats released.")
    return redirect('booking:my_bookings')

