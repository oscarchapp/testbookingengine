from datetime import date, timedelta

from django.test import TestCase, override_settings
from django.urls import reverse

from .forms import MAX_BOOKING_DATE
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


@override_settings(
    STATICFILES_STORAGE="django.contrib.staticfiles.storage.StaticFilesStorage"
)
class EditBookingDatesTests(TestCase):
    def setUp(self):
        self.room_type = Room_type.objects.create(
            name="TestType",
            price=20.0,
            max_guests=2,
        )
        self.room = Room.objects.create(
            room_type=self.room_type,
            name="Room 1.1",
            description="Test room",
        )
        self.customer = Customer.objects.create(
            name="Test Customer",
            email="test@example.com",
            phone="123",
        )

    def test_get_edit_dates_page_renders(self):
        today = date.today()
        booking = Booking.objects.create(
            state="NEW",
            checkin=today + timedelta(days=1),
            checkout=today + timedelta(days=3),
            room=self.room,
            guests=1,
            customer=self.customer,
            total=40.0,
            code="BOOKTEST",
        )

        url = reverse("edit_booking_dates", kwargs={"pk": booking.id})
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Editar fechas")

    def test_edit_dates_success_updates_dates_and_total(self):
        today = date.today()
        booking = Booking.objects.create(
            state="NEW",
            checkin=today + timedelta(days=1),
            checkout=today + timedelta(days=3),
            room=self.room,
            guests=1,
            customer=self.customer,
            total=40.0,
            code="BOOKTES1",
        )

        new_checkin = today + timedelta(days=2)
        new_checkout = today + timedelta(days=5)
        url = reverse("edit_booking_dates", kwargs={"pk": booking.id})
        resp = self.client.post(
            url,
            data={
                "checkin": new_checkin.strftime("%Y-%m-%d"),
                "checkout": new_checkout.strftime("%Y-%m-%d"),
            },
        )
        self.assertEqual(resp.status_code, 302)

        booking.refresh_from_db()
        self.assertEqual(booking.checkin, new_checkin)
        self.assertEqual(booking.checkout, new_checkout)
        self.assertAlmostEqual(booking.total, 60.0, places=2)  # 3 nights * 20.0

    def test_edit_dates_rejects_when_room_not_available(self):
        today = date.today()
        booking = Booking.objects.create(
            state="NEW",
            checkin=today + timedelta(days=1),
            checkout=today + timedelta(days=3),
            room=self.room,
            guests=1,
            customer=self.customer,
            total=40.0,
            code="BOOKTES2",
        )
        # Another confirmed booking occupying the desired new range
        Booking.objects.create(
            state="NEW",
            checkin=today + timedelta(days=4),
            checkout=today + timedelta(days=6),
            room=self.room,
            guests=1,
            customer=self.customer,
            total=40.0,
            code="BOOKCON1",
        )

        url = reverse("edit_booking_dates", kwargs={"pk": booking.id})
        resp = self.client.post(
            url,
            data={
                "checkin": (today + timedelta(days=5)).strftime("%Y-%m-%d"),
                "checkout": (today + timedelta(days=7)).strftime("%Y-%m-%d"),
            },
        )
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "No hay disponibilidad para las fechas seleccionadas")

        booking.refresh_from_db()
        self.assertEqual(booking.checkin, today + timedelta(days=1))
        self.assertEqual(booking.checkout, today + timedelta(days=3))

    def test_edit_dates_rejects_invalid_range(self):
        today = date.today()
        booking = Booking.objects.create(
            state="NEW",
            checkin=today + timedelta(days=1),
            checkout=today + timedelta(days=3),
            room=self.room,
            guests=1,
            customer=self.customer,
            total=40.0,
            code="BOOKTES3",
        )

        url = reverse("edit_booking_dates", kwargs={"pk": booking.id})
        resp = self.client.post(
            url,
            data={
                "checkin": (today + timedelta(days=5)).strftime("%Y-%m-%d"),
                "checkout": (today + timedelta(days=5)).strftime("%Y-%m-%d"),
            },
        )
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "La fecha de salida debe ser posterior a la fecha de entrada.")

    def test_edit_dates_rejects_after_max_date(self):
        today = date.today()
        booking = Booking.objects.create(
            state="NEW",
            checkin=today + timedelta(days=1),
            checkout=today + timedelta(days=3),
            room=self.room,
            guests=1,
            customer=self.customer,
            total=40.0,
            code="BOOKTES4",
        )

        url = reverse("edit_booking_dates", kwargs={"pk": booking.id})
        resp = self.client.post(
            url,
            data={
                "checkin": MAX_BOOKING_DATE.strftime("%Y-%m-%d"),
                "checkout": (MAX_BOOKING_DATE + timedelta(days=1)).strftime("%Y-%m-%d"),
            },
        )
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "La fecha de salida no puede ser posterior")
