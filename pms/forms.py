from datetime import datetime

from django import forms
from django.forms import ModelForm

from .models import Booking, Customer


class RoomSearchForm(ModelForm):
    class Meta:
        model = Booking
        fields = ['checkin', 'checkout', 'guests']
        labels = {
            "guests": "Huéspedes"
        }
        widgets = {
            'checkin': forms.DateInput(attrs={'type': 'date', 'min': datetime.today().strftime('%Y-%m-%d')}),
            'checkout': forms.DateInput(
                attrs={'type': 'date', 'max': datetime.today().replace(month=12, day=31).strftime('%Y-%m-%d')}),
            'guests': forms.DateInput(attrs={'type': 'number', 'min': 1, 'max': 4}),
        }


class RoomFilterForm(forms.Form):
    name = forms.CharField(
        label="Nombre de habitación",
        required=False,
        max_length=100,
        widget=forms.TextInput(attrs={"placeholder": "Ej: Room 1"})
    )


class CustomerForm(ModelForm):
    class Meta:
        model = Customer
        fields = "__all__"
        labels = {
            "name": "Nombre y apellido",
            "phone": "Teléfono"
        }


class BookingForm(ModelForm):
    class Meta:
        model = Booking
        fields = "__all__"
        labels = {
        }
        widgets = {
            'checkin': forms.HiddenInput(),
            'checkout': forms.HiddenInput(),
            'guests': forms.HiddenInput()
        }


class BookingFormExcluded(ModelForm):
    class Meta:
        model = Booking
        exclude = ["customer", "room", "code"]
        labels = {
        }
        widgets = {
            'checkin': forms.HiddenInput(),
            'checkout': forms.HiddenInput(),
            'guests': forms.HiddenInput(),
            'total': forms.HiddenInput(),
            'state': forms.HiddenInput(),
        }


class BookingDateEditForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ["checkin", "checkout"]
        labels = {
            "checkin": "Fecha de entrada",
            "checkout": "Fecha de salida",
        }
        widgets = {
            'checkin': forms.DateInput(attrs={'type': 'date', 'min': datetime.today().strftime('%Y-%m-%d')}),
            'checkout': forms.DateInput(
                attrs={'type': 'date', 'max': datetime.today().replace(month=12, day=31).strftime('%Y-%m-%d')}),
        }

    def __init__(self, *args, **kwargs):
        self.booking = kwargs.pop("booking", None)
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned_data = super().clean()
        checkin = cleaned_data.get("checkin")
        checkout = cleaned_data.get("checkout")

        if checkin and checkout and checkout <= checkin:
            raise forms.ValidationError("La fecha de salida debe ser posterior a la fecha de entrada")

        return cleaned_data

    def has_availability(self):
        if not self.is_valid() or not self.booking:
            return False

        checkin = self.cleaned_data["checkin"]
        checkout = self.cleaned_data["checkout"]
        overlapping_bookings = (
            Booking.objects
            .filter(room=self.booking.room, state=Booking.NEW)
            .exclude(id=self.booking.id)
            .filter(checkin__lt=checkout, checkout__gt=checkin)
        )
        return not overlapping_bookings.exists()

    def save(self, commit=True):
        booking = super().save(commit=False)
        total_days = (booking.checkout - booking.checkin).days
        booking.total = total_days * booking.room.room_type.price
        if commit:
            booking.save()
        return booking
