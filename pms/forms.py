from datetime import datetime
from django import forms
from django.forms import ModelForm

from .models import Booking, Customer, Room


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
    def clean(self):
        cleaned_data = super().clean()

        checkin = cleaned_data.get("checkin")
        checkout = cleaned_data.get("checkout")

        if checkin and checkout:
            if checkin >= checkout:
                raise forms.ValidationError("La fecha de salida debe ser posterior al check-in")

        
        overlap = Booking.objects.filter(
            checkin__lt=checkout,
            checkout__gt=checkin
        )

        if self.instance.pk:
            overlap = overlap.exclude(pk=self.instance.pk)

        if overlap.exists():
            raise forms.ValidationError(
                "La habitación no está disponible en las fechas seleccionadas"
            )

        return cleaned_data
    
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
