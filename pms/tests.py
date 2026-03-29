from datetime import date

from django.test import TestCase, Client
from django.urls import reverse

from .models import Room, Room_type, Booking, Customer


class DashboardOccupancyTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.room_type = Room_type.objects.create(name="Individual", price=20, max_guests=1)
        self.room1 = Room.objects.create(name="Room 1", room_type=self.room_type, description="")
        self.room2 = Room.objects.create(name="Room 2", room_type=self.room_type, description="")
        self.customer = Customer.objects.create(name="Test", email="test@test.com", phone="123")

    def test_occupancy_zero_when_no_bookings(self):
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["dashboard"]["occupancy"], 0)

    def test_occupancy_with_confirmed_bookings(self):
        Booking.objects.create(
            checkin=date(2025, 1, 1), checkout=date(2025, 1, 3),
            room=self.room1, customer=self.customer,
            guests=1, total=40, code="AAAA1111", state="NEW"
        )
        response = self.client.get(reverse("dashboard"))
        # 1 confirmed / 2 rooms = 50%
        self.assertEqual(response.context["dashboard"]["occupancy"], 50.0)

    def test_occupancy_ignores_deleted_bookings(self):
        Booking.objects.create(
            checkin=date(2025, 1, 1), checkout=date(2025, 1, 3),
            room=self.room1, customer=self.customer,
            guests=1, total=40, code="AAAA1111", state="DEL"
        )
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.context["dashboard"]["occupancy"], 0)

    def test_occupancy_100_percent(self):
        Booking.objects.create(
            checkin=date(2025, 1, 1), checkout=date(2025, 1, 3),
            room=self.room1, customer=self.customer,
            guests=1, total=40, code="AAAA1111", state="NEW"
        )
        Booking.objects.create(
            checkin=date(2025, 1, 1), checkout=date(2025, 1, 3),
            room=self.room2, customer=self.customer,
            guests=1, total=40, code="BBBB2222", state="NEW"
        )
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.context["dashboard"]["occupancy"], 100.0)

    def test_occupancy_no_rooms(self):
        Room.objects.all().delete()
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.context["dashboard"]["occupancy"], 0)
