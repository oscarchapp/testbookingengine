from datetime import date

from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Booking, Customer, Room, Room_type


@override_settings(STATICFILES_STORAGE="django.contrib.staticfiles.storage.StaticFilesStorage")
class DashboardViewTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.dashboard_url = reverse("dashboard")

        cls.room_type = Room_type.objects.create(
            name="Double",
            price=30,
            max_guests=2,
        )

        cls.room_one = Room.objects.create(
            room_type=cls.room_type,
            name="Room 1.1",
        )
        cls.room_two = Room.objects.create(
            room_type=cls.room_type,
            name="Room 1.2",
        )
        cls.room_three = Room.objects.create(
            room_type=cls.room_type,
            name="Room 1.3",
        )

        cls.customer = Customer.objects.create(
            name="John Doe",
            email="john@example.com",
            phone="123456789",
        )

    def create_booking(self, room, state=Booking.NEW, total=60, code=None):
        return Booking.objects.create(
            state=state,
            checkin=date.today(),
            checkout=date.today(),
            room=room,
            guests=1,
            customer=self.customer,
            total=total,
            code=code or f"CODE{Booking.objects.count() + 1:04d}",
        )

    def test_dashboard_renders_occupancy_widget(self):
        response = self.client.get(self.dashboard_url)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "% Ocupación")
        self.assertEqual(response.context["dashboard"]["occupancy_percentage"], 0)

    def test_dashboard_calculates_occupancy_percentage_from_active_bookings(self):
        self.create_booking(room=self.room_one, state=Booking.NEW)
        self.create_booking(room=self.room_two, state=Booking.NEW)

        response = self.client.get(self.dashboard_url)

        self.assertEqual(response.status_code, 200)
        self.assertAlmostEqual(
            response.context["dashboard"]["occupancy_percentage"],
            66.7,
            places=1,
        )
        self.assertContains(response, "66.7%")

    def test_dashboard_excludes_deleted_bookings_from_occupancy_percentage(self):
        self.create_booking(room=self.room_one, state=Booking.NEW)
        self.create_booking(room=self.room_two, state=Booking.DELETED)

        response = self.client.get(self.dashboard_url)

        self.assertEqual(response.status_code, 200)
        self.assertAlmostEqual(
            response.context["dashboard"]["occupancy_percentage"],
            33.3,
            places=1,
        )
        self.assertContains(response, "33.3%")

    def test_dashboard_excludes_deleted_bookings_from_new_bookings_count(self):
        self.create_booking(room=self.room_one, state=Booking.NEW)
        self.create_booking(room=self.room_two, state=Booking.DELETED)

        response = self.client.get(self.dashboard_url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["dashboard"]["new_bookings"], 1)

    def test_dashboard_sets_zero_occupancy_when_there_are_no_rooms(self):
        Room.objects.all().delete()

        response = self.client.get(self.dashboard_url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["dashboard"]["occupancy_percentage"], 0)
