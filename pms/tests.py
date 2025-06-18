from django.test import TestCase, Client
from django.urls import reverse
from datetime import date, timedelta
from .models import Room_type, Room, Customer, Booking

class EditBookingReservationViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.room_type = Room_type.objects.create(name="Doble", price=100, max_guests=2)
        self.room = Room.objects.create(room_type=self.room_type, name="101", description="Vista al mar")
        self.customer = Customer.objects.create(name="Juan Perez", email="juan@test.com", phone="123456789")
        self.booking = Booking.objects.create(
            state="NEW",
            checkin=date.today() + timedelta(days=1),
            checkout=date.today() + timedelta(days=3),
            room=self.room,
            guests=2,
            customer=self.customer,
            total=200,
            code="ABC12345"
        )

    def test_get_form_shows_booking_data(self):
        url = reverse('edit_booking_reservation', args=[self.booking.id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.booking.code)
        self.assertContains(response, self.customer.name)

    def test_search_available_rooms(self):
        url = reverse('edit_booking_reservation', args=[self.booking.id])
        checkin = (date.today() + timedelta(days=5)).strftime('%Y-%m-%d')
        checkout = (date.today() + timedelta(days=7)).strftime('%Y-%m-%d')
        response = self.client.get(url, {'checkin': checkin, 'checkout': checkout, 'guests': 2})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Habitaciones disponibles")
        self.assertContains(response, self.room.name)

    def test_change_booking_dates_success(self):
        url = reverse('edit_booking_reservation', args=[self.booking.id])
        checkin = (date.today() + timedelta(days=10)).strftime('%Y-%m-%d')
        checkout = (date.today() + timedelta(days=12)).strftime('%Y-%m-%d')
        data = {
            'booking-room': self.room.id,
            'booking-checkin': checkin,
            'booking-checkout': checkout,
            'booking-guests': 2
        }
        response = self.client.post(url, data, follow=True)
        self.assertEqual(response.status_code, 200)
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.checkin.strftime('%Y-%m-%d'), checkin)
        self.assertEqual(self.booking.checkout.strftime('%Y-%m-%d'), checkout)

    def test_change_booking_dates_overlap(self):
        # Crear otra reserva que se solape
        Booking.objects.create(
            state="NEW",
            checkin=date.today() + timedelta(days=15),
            checkout=date.today() + timedelta(days=17),
            room=self.room,
            guests=2,
            customer=self.customer,
            total=200,
            code="ZZZ99999"
        )
        url = reverse('edit_booking_reservation', args=[self.booking.id])
        data = {
            'booking-room': self.room.id,
            'booking-checkin': (date.today() + timedelta(days=16)).strftime('%Y-%m-%d'),
            'booking-checkout': (date.today() + timedelta(days=18)).strftime('%Y-%m-%d'),
            'booking-guests': 2
        }
        response = self.client.post(url, data, follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "no está disponible")
