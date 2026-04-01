from datetime import date, timedelta

from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Booking, Customer, Room, Room_type


@override_settings(STATICFILES_STORAGE="django.contrib.staticfiles.storage.StaticFilesStorage")
class EditBookingDatesViewTests(TestCase):
    def setUp(self):
        self.today = date.today()

        self.room_type = Room_type.objects.create(
            name="Doble",
            price=30,
            max_guests=2,
        )
        self.room = Room.objects.create(
            room_type=self.room_type,
            name="Room 1.1",
            description="Test room",
        )
        self.customer = Customer.objects.create(
            name="Test User",
            email="test@example.com",
            phone="123456789",
        )
        self.booking = Booking.objects.create(
            room=self.room,
            customer=self.customer,
            checkin=self.today,
            checkout=self.today + timedelta(days=2),
            guests=2,
            total=60,
            code="ABC12345",
            state=Booking.NEW,
        )
        self.url = reverse("edit_booking_dates", args=[self.booking.id])

    def test_edit_dates_page_renders_with_initial_data(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, str(self.booking.checkin))
        self.assertContains(response, str(self.booking.checkout))

    def test_valid_date_update_updates_booking_dates(self):
        new_checkin = self.today + timedelta(days=5)
        new_checkout = new_checkin + timedelta(days=2)

        response = self.client.post(self.url, {
            "checkin": new_checkin,
            "checkout": new_checkout,
        })

        self.assertEqual(response.status_code, 302)
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.checkin, new_checkin)
        self.assertEqual(self.booking.checkout, new_checkout)

    def test_valid_date_update_recalculates_total(self):
        new_checkin = self.today + timedelta(days=10)
        new_checkout = new_checkin + timedelta(days=3)

        response = self.client.post(self.url, {
            "checkin": new_checkin,
            "checkout": new_checkout,
        })

        self.assertEqual(response.status_code, 302)
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.total, 3 * self.room_type.price)

    def test_booking_does_not_conflict_with_itself(self):
        response = self.client.post(self.url, {
            "checkin": self.booking.checkin,
            "checkout": self.booking.checkout,
        })

        self.assertEqual(response.status_code, 302)

    def test_overlapping_new_booking_blocks_date_update(self):
        Booking.objects.create(
            room=self.room,
            customer=self.customer,
            checkin=self.today + timedelta(days=3),
            checkout=self.today + timedelta(days=6),
            guests=2,
            total=90,
            code="XYZ12345",
            state=Booking.NEW,
        )

        response = self.client.post(self.url, {
            "checkin": self.today + timedelta(days=4),
            "checkout": self.today + timedelta(days=7),
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No hay disponibilidad para las fechas seleccionadas")
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.checkin, self.today)
        self.assertEqual(self.booking.checkout, self.today + timedelta(days=2))

    def test_deleted_booking_does_not_block_date_update(self):
        new_checkin = self.today + timedelta(days=4)
        new_checkout = self.today + timedelta(days=7)

        Booking.objects.create(
            room=self.room,
            customer=self.customer,
            checkin=self.today + timedelta(days=3),
            checkout=self.today + timedelta(days=6),
            guests=2,
            total=90,
            code="DEL12345",
            state=Booking.DELETED,
        )

        response = self.client.post(self.url, {
            "checkin": new_checkin,
            "checkout": new_checkout,
        })

        self.assertEqual(response.status_code, 302)
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.checkin, new_checkin)
        self.assertEqual(self.booking.checkout, new_checkout)

    def test_adjacent_dates_follow_same_overlap_rule_as_create(self):
        Booking.objects.create(
            room=self.room,
            customer=self.customer,
            checkin=self.today + timedelta(days=3),
            checkout=self.today + timedelta(days=6),
            guests=2,
            total=90,
            code="ADJ12345",
            state=Booking.NEW,
        )

        response = self.client.post(self.url, {
            "checkin": self.today + timedelta(days=6),
            "checkout": self.today + timedelta(days=8),
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No hay disponibilidad para las fechas seleccionadas")
