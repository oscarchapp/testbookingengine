from django import forms
from django.forms import ModelForm

from django.utils.timezone import now

from .models import Booking, Customer


today_str = now().date().strftime('%Y-%m-%d')
end_of_year_str = now().date().replace(month=12, day=31).strftime('%Y-%m-%d')

class RoomSearchForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ['checkin', 'checkout', 'guests']
        labels = {
            "guests": "Huéspedes"
        }
        widgets = {
            'checkin': forms.DateInput(attrs={
                'type': 'date',
                'min': today_str,
                'id': 'id_checkin',
            }),
            'checkout': forms.DateInput(attrs={
                'type': 'date',
                'min': today_str,
                'max': end_of_year_str,
                'id': 'id_checkout',
            }),
            'guests': forms.NumberInput(attrs={
                'type': 'number',
                'min': 1,
                'max': 4,
                'id': 'id_guests',
            }),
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

class EditBookingDetailForm(RoomSearchForm):
    class Meta(RoomSearchForm.Meta):
        model = Booking
        fields = ['checkin', 'checkout']
        widgets = {
            'checkin': forms.DateInput(attrs={
                'type': 'date',
                'min': today_str,
                'id': 'id_checkin',
            }),
            'checkout': forms.DateInput(attrs={
                'type': 'date',
                'min': today_str,
                'max': end_of_year_str,
                'id': 'id_checkout',
            }),
        }
        
    def clean(self):
        cleaned_data = super().clean() 
        
        checkin = cleaned_data.get('checkin')
        checkout = cleaned_data.get('checkout')

        current_booking = self.instance

        if checkin and checkout:
            if checkin >= checkout:
                self.add_error('checkout', "La fecha de salida debe ser posterior a la fecha de entrada.")
                
            room = current_booking.room 
            
            overlapping_bookings = Booking.objects.filter(
                room=room, 
                state=Booking.NEW, 
                checkin__lt=checkout, 
                checkout__gt=checkin
            ).exclude(id=current_booking.id)

            if overlapping_bookings.exists():
                self.add_error('checkin', "No hay disponibilidad para las fechas seleccionadas en esta habitación.")

        return cleaned_data