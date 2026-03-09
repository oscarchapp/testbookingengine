from datetime import date, timedelta

from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Booking, Customer, Room, Room_type


@override_settings(
    STATICFILES_STORAGE="django.contrib.staticfiles.storage.StaticFilesStorage"
)
class RoomsFilterTests(TestCase):
    def setUp(self):
        self.room_type = Room_type.objects.create(
            name="TestType",
            price=10.0,
            max_guests=2,
        )
        Room.objects.create(
            room_type=self.room_type,
            name="Room 1.1",
            description="Test room 1.1",
        )
        Room.objects.create(
            room_type=self.room_type,
            name="Room 1.2",
            description="Test room 1.2",
        )
        Room.objects.create(
            room_type=self.room_type,
            name="Room 2.1",
            description="Test room 2.1",
        )

    def test_rooms_without_filter_lists_all_rooms(self):
        url = reverse("rooms")
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Room 1.1")
        self.assertContains(resp, "Room 1.2")
        self.assertContains(resp, "Room 2.1")

    def test_rooms_filter_partial_name(self):
        url = reverse("rooms")
        resp = self.client.get(url, {"name": "Room 1"})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Room 1.1")
        self.assertContains(resp, "Room 1.2")
        self.assertNotContains(resp, "Room 2.1")

    def test_rooms_filter_is_case_insensitive(self):
        url = reverse("rooms")
        resp = self.client.get(url, {"name": "room 1"})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Room 1.1")
        self.assertContains(resp, "Room 1.2")
        self.assertNotContains(resp, "Room 2.1")

    def test_rooms_filter_empty_or_whitespace_behaves_like_no_filter(self):
        url = reverse("rooms")
        resp = self.client.get(url, {"name": "   "})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Room 1.1")
        self.assertContains(resp, "Room 1.2")
        self.assertContains(resp, "Room 2.1")


@override_settings(
    STATICFILES_STORAGE="django.contrib.staticfiles.storage.StaticFilesStorage"
)
class DashboardOccupancyTests(TestCase):
    def setUp(self):
        self.room_type = Room_type.objects.create(
            name="TestType",
            price=10.0,
            max_guests=2,
        )
        self.rooms = [
            Room.objects.create(
                room_type=self.room_type,
                name=f"Room {i}",
                description=f"Test room {i}",
            )
            for i in range(1, 5)
        ]
        self.customer = Customer.objects.create(
            name="Test Customer",
            email="test@example.com",
            phone="123",
        )

    def test_dashboard_occupancy_pct_counts_only_new_bookings_occupying_today(self):
        today = date.today()

        # Counts: state NEW and checkin <= today < checkout
        Booking.objects.create(
            state="NEW",
            checkin=today - timedelta(days=1),
            checkout=today + timedelta(days=1),
            room=self.rooms[0],
            guests=1,
            customer=self.customer,
            total=10.0,
            code="ABCDEFG1",
        )

        # Does not count: outside of today range
        Booking.objects.create(
            state="NEW",
            checkin=today + timedelta(days=5),
            checkout=today + timedelta(days=6),
            room=self.rooms[1],
            guests=1,
            customer=self.customer,
            total=10.0,
            code="ABCDEFG2",
        )

        # Does not count: cancelled
        Booking.objects.create(
            state="DEL",
            checkin=today - timedelta(days=1),
            checkout=today + timedelta(days=1),
            room=self.rooms[2],
            guests=1,
            customer=self.customer,
            total=10.0,
            code="ABCDEFG3",
        )

        url = reverse("dashboard")
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)

        occupancy_pct = resp.context["dashboard"]["occupancy_pct"]
        self.assertAlmostEqual(occupancy_pct, 25.0, places=2)

    def test_dashboard_occupancy_pct_is_zero_when_no_rooms_exist(self):
        Room.objects.all().delete()

        url = reverse("dashboard")
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)

        occupancy_pct = resp.context["dashboard"]["occupancy_pct"]
        self.assertEqual(occupancy_pct, 0)
