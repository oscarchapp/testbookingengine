from django.test import TestCase, override_settings
from django.urls import reverse
from .models import Room, Room_type, Booking, Customer
import datetime

# Create your tests here.

@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class EditBookingDatesTest(TestCase):
    def setUp(self):
        self.room_type = Room_type.objects.create(name='Simple', price=20, max_guests=1)
        self.room = Room.objects.create(room_type=self.room_type, name='Room 7.1', description='descripcion')
        self.customer = Customer.objects.create(name="Cliente1", email="cliente1@test.com", phone="123123123")

        self.booking1 = Booking.objects.create(
            state='NEW',
            checkin=datetime.date(2026, 7, 10),
            checkout=datetime.date(2026, 7, 12),
            room=self.room,
            guests=1,
            customer=self.customer,
            total=40,
            code='B1'
        )

        self.booking2 = Booking.objects.create(
            state='NEW',
            checkin=datetime.date(2026, 7, 15),
            checkout=datetime.date(2026, 7, 20),
            room=self.room,
            guests=1,
            customer=self.customer,
            total=100,
            code='B2'
        )

    """Valida que se realiza el cambio de fecha correctamente."""
    def test_succesful_date_change(self):
        url = reverse('edit_booking_date', kwargs={'pk': self.booking2.id})

        data = {
            'checkin': '2026-12-26',
            'checkout': '2026-12-30'
        }

        response = self.client.post(url, data)

        self.booking2.refresh_from_db()
        self.assertEqual(self.booking2.checkin, datetime.date(2026, 12, 26))
        self.assertRedirects(response, reverse('home'))

    """Valida que si se solapan las fechas con otra reserva, de error."""
    def test_overlap_validation_error(self):
        url = reverse('edit_booking_date', kwargs={'pk': self.booking2.id})

        data = {
            'checkin': '2026-7-11',
            'checkout': '2026-7-15'
        }

        response = self.client.post(url, data)
        self.assertContains(response, "No hay disponibilidad para las fechas seleccionadas.")
        self.booking2.refresh_from_db()
        self.assertEqual(self.booking2.checkin, datetime.date(2026, 7, 15))

