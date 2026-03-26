from django.test import TestCase

from django.test import TestCase
from django.urls import reverse
from .models import Booking, Customer, Room, Room_type
from .forms import BookingForm

import datetime

class RoomsFilterApiTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.type_standard = Room_type.objects.create(name="Standard", price=50, max_guests=2)
        cls.type_deluxe = Room_type.objects.create(name="Deluxe", price=150, max_guests=2)

        Room.objects.create(name="Habitación Azul", room_type=cls.type_standard)
        Room.objects.create(name="Habitación Roja", room_type=cls.type_standard)
        Room.objects.create(name="Suite Roja", room_type=cls.type_deluxe)

    def test_rooms_filter_partial(self):
        response = self.client.get(reverse('rooms_by_name'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Habitación Azul")
        self.assertContains(response, "Habitación Roja")
        self.assertContains(response, "Suite Roja")

        response = self.client.get(reverse('rooms_by_name'), {'name': 'Roja'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Habitación Roja")
        self.assertContains(response, "Suite Roja")
        self.assertNotContains(response, "Habitación Azul")

        response = self.client.get(reverse('rooms_by_name'), {'name': 'Verde'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No se encontraron habitaciones")

class BookingFormTest(TestCase):

    def setUp(self):
        self.room_type = Room_type.objects.create(name="Standard", price=50, max_guests=2)
        self.room = Room.objects.create(name="101", room_type=self.room_type)
        self.customer = Customer.objects.create(name="test", email="test@mail.com",phone="666")

        self.existing_booking = Booking.objects.create(
            room=self.room,
            checkin=datetime.date(2026, 1, 10),
            checkout=datetime.date(2026, 1, 15),
            guests=2,
            total=2
        )
    
    def test_valid_booking(self):
        form = BookingForm(data={
            "room": self.room.id,
            "checkin": datetime.date(2026, 1, 16),
            "checkout": datetime.date(2026, 1, 20),
            "guests": 2,"state": "NEW",
            "customer": 1,
            "code": 1,
            "guests": 2,
            "total": 2
        })

        self.assertTrue(form.is_valid())
    
    def test_overlapping_booking(self):
        form = BookingForm(data={
            "room": self.room.id,
            "checkin": datetime.date(2026, 1, 12),
            "checkout": datetime.date(2026, 1, 18),
            "guests": 2
        })

        self.assertFalse(form.is_valid())
        self.assertIn("no está disponible", str(form.errors))

    def test_invalid_dates(self):
        form = BookingForm(data={
            "room": self.room.id,
            "checkin": datetime.date(2026, 1, 20),
            "checkout": datetime.date(2026, 1, 10),
            "guests": 2
        })
        
        self.assertFalse(form.is_valid())
        self.assertIn("fecha de salida debe ser posterior al check-in", str(form.errors))