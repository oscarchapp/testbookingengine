from django.test import TestCase, override_settings
from django.urls import reverse
from datetime import date, timedelta
from ..models import Room, Room_type, Booking, Customer


@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class EditBookingDateTest(TestCase):

    def setUp(self):
        room_type = Room_type.objects.create(name="Suite", price=100, max_guests=2)
        self.customer = Customer.objects.create(name="Test", email="t@t.com", phone="123")
        self.room = Room.objects.create(name="R1", description="", room_type=room_type)
        self.today = date.today()

        self.booking = Booking.objects.create(
            room=self.room,
            customer=self.customer,
            state=Booking.NEW,
            checkin=self.today + timedelta(days=5),
            checkout=self.today + timedelta(days=7),
            guests=2,
            total=200,
            code="BOOK0001",
        )

    def test_edit_booking_date_success(self):
        new_checkin = self.today + timedelta(days=10)
        new_checkout = self.today + timedelta(days=12)

        response = self.client.post(
            reverse("edit_booking_dates", args=[self.booking.id]),
            {'checkin': new_checkin.isoformat(), 'checkout': new_checkout.isoformat()}
        )

        self.booking.refresh_from_db()
        self.assertEqual(self.booking.checkin, new_checkin)
        self.assertEqual(self.booking.checkout, new_checkout)
        self.assertRedirects(response, '/')

    def test_edit_booking_date_conflict_rejected(self):
        Booking.objects.create(
            room=self.room,
            customer=self.customer,
            state=Booking.NEW,
            checkin=self.today + timedelta(days=15),
            checkout=self.today + timedelta(days=18),
            guests=2,
            total=300,
            code="BOOK0002",
        )

        new_checkin = self.today + timedelta(days=14)
        new_checkout = self.today + timedelta(days=16)

        response = self.client.post(
            reverse("edit_booking_dates", args=[self.booking.id]),
            {'checkin': new_checkin.isoformat(), 'checkout': new_checkout.isoformat()}
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No hay disponibilidad")

    def test_cancelled_booking_not_blocking(self):
        Booking.objects.create(
            room=self.room,
            customer=self.customer,
            state=Booking.DELETED,
            checkin=self.today + timedelta(days=20),
            checkout=self.today + timedelta(days=22),
            guests=2,
            total=200,
            code="BOOK0003",
        )

        new_checkin = self.today + timedelta(days=20)
        new_checkout = self.today + timedelta(days=22)

        response = self.client.post(
            reverse("edit_booking_dates", args=[self.booking.id]),
            {'checkin': new_checkin.isoformat(), 'checkout': new_checkout.isoformat()}
        )

        self.assertRedirects(response, '/')

    def test_concurrent_edit_protection(self):
        other_booking = Booking.objects.create(
            room=self.room,
            customer=self.customer,
            state=Booking.NEW,
            checkin=self.today + timedelta(days=15),
            checkout=self.today + timedelta(days=18),
            guests=2,
            total=300,
            code="BOOK0004",
        )

        new_checkin = self.today + timedelta(days=14)
        new_checkout = self.today + timedelta(days=16)

        response = self.client.post(
            reverse("edit_booking_dates", args=[self.booking.id]),
            {'checkin': new_checkin.isoformat(), 'checkout': new_checkout.isoformat()}
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No hay disponibilidad")

        self.booking.refresh_from_db()
        self.assertEqual(self.booking.checkin, self.today + timedelta(days=5))
        self.assertEqual(self.booking.checkout, self.today + timedelta(days=7))

