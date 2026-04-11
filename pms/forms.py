from datetime import date, datetime
from django import forms
from django.forms import ModelForm

from .models import Booking, Customer

MAX_BOOKING_DATE = date(2026, 12, 31)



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


class BookingDatesForm(forms.Form):
    checkin = forms.DateField(
        label="Check-in",
        widget=forms.DateInput(attrs={
            "type": "date",
            "min": date.today().isoformat(),
            "max": MAX_BOOKING_DATE.isoformat(),
            "class": "form-control",
        }),
    )
    checkout = forms.DateField(
        label="Check-out",
        widget=forms.DateInput(attrs={
            "type": "date",
            "min": date.today().isoformat(),
            "max": MAX_BOOKING_DATE.isoformat(),
            "class": "form-control",
        }),
    )

    def __init__(self, *args, room, booking_id, **kwargs):
        super().__init__(*args, **kwargs)
        self._room = room
        self._booking_id = booking_id

    def clean(self):
        cleaned_data = super().clean()
        checkin = cleaned_data.get("checkin")
        checkout = cleaned_data.get("checkout")

        if not checkin or not checkout:
            return cleaned_data

        if checkout <= checkin:
            raise forms.ValidationError(
                "La fecha de check-out debe ser posterior al check-in."
            )

        if checkout > MAX_BOOKING_DATE:
            raise forms.ValidationError(
                f"La fecha máxima de check-out es {MAX_BOOKING_DATE.strftime('%d/%m/%Y')}."
            )

        overlaps = (
            Booking.objects
            .filter(
                room=self._room,
                state=Booking.NEW,
                checkin__lt=checkout,
                checkout__gt=checkin,
            )
            .exclude(pk=self._booking_id)
            .exists()
        )
        if overlaps:
            raise forms.ValidationError(
                "No hay disponibilidad para las fechas seleccionadas."
            )

        return cleaned_data

