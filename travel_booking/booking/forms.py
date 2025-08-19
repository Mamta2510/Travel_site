from django import forms # type: ignore
from django.contrib.auth.forms import UserCreationForm # type: ignore
from django.contrib.auth import get_user_model # type: ignore
from .models import UserProfile
from .models import Booking, TravelOption

User = get_user_model()

class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")

class ProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ("phone", "address")
    
class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ("num_seats",)
        widgets = {
            "num_seats": forms.NumberInput(attrs={"min": 1})
        }

    def __init__(self, *args, travel_option: TravelOption = None, **kwargs):
        # pass travel_option when creating form in view
        self.travel_option = travel_option
        super().__init__(*args, **kwargs)

    def clean_num_seats(self):
        seats = self.cleaned_data.get("num_seats")
        if seats is None or seats < 1:
            raise forms.ValidationError("Please request at least 1 seat.")
        if self.travel_option and seats > self.travel_option.available_seats:
            raise forms.ValidationError("Not enough seats available.")
        return seats
