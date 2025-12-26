from django import forms
from django.forms import ModelForm
from datetime import date, datetime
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
    """Formulario solo para editar fechas de reserva"""
    checkin = forms.DateField(
        label="Fecha de entrada",
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control','min': date.today().strftime('%Y-%m-%d') }),
        required=True,
        input_formats=['%Y-%m-%d', '%d/%m/%Y', '%d-%m-%Y']
    )
    checkout = forms.DateField(
        label="Fecha de salida",
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control','min': date.today().strftime('%Y-%m-%d')}),
        required=True,
        input_formats=['%Y-%m-%d', '%d/%m/%Y', '%d-%m-%Y']
    )
    
    def clean(self):
        cleaned_data = super().clean()
        checkin = cleaned_data.get('checkin')
        checkout = cleaned_data.get('checkout')
        
        if checkin and checkout:
            # Validar que checkout sea posterior a checkin
            if checkout <= checkin:
                raise forms.ValidationError("La fecha de salida debe ser posterior a la fecha de entrada.")
            
            # Validar que no sea en el pasado (opcional)
            # Use datetime.today().date() to avoid relying on a name 'date' being in scope
            today = datetime.today().date()
            if checkin < today:
                raise forms.ValidationError("No se pueden seleccionar fechas en el pasado.")
        
        return cleaned_data