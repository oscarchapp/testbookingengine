from datetime import date

from django.test import TestCase, override_settings
from django.urls import reverse

from pms.models import Booking, Customer, Room, Room_type

# Create your tests here.
@override_settings(STATICFILES_STORAGE="django.contrib.staticfiles.storage.StaticFilesStorage")
class EditBookingDatesViewTest(TestCase):
    def setUp(self):
        self.room_type = Room_type.objects.create(
            name="Single",
            max_guests=1,
            price=20
        )

        self.room_1 = Room.objects.create(name="Room 1.1", room_type=self.room_type)
        self.room_2 = Room.objects.create(name="Room 1.2", room_type=self.room_type)

        self.customer = Customer.objects.create(
            name="John Doe",
            email="john@example.com",
            phone="123456789"
        )

        self.booking = Booking.objects.create(
            room=self.room_1,
            customer=self.customer,
            checkin=date(2022, 1, 10),
            checkout=date(2022, 1, 12),
            guests=1,
            total=40,
            code="ABC123",
            state="NEW"
        )

    def test_booking_dates_are_updated_when_room_is_available(self):
        response = self.client.post(
            reverse("edit_booking_dates", kwargs={"pk": self.booking.id}),
            {
                "checkin": "2022-01-15",
                "checkout": "2022-01-18",
            }
        )

        self.assertEqual(response.status_code, 302)

        self.booking.refresh_from_db()
        self.assertEqual(self.booking.checkin, date(2022, 1, 15))
        self.assertEqual(self.booking.checkout, date(2022, 1, 18))

    def test_error_is_shown_when_dates_overlap_with_another_booking(self):
        Booking.objects.create(
            room=self.room_1,
            customer=self.customer,
            checkin=date(2022, 1, 14),
            checkout=date(2022, 1, 16),
            guests=1,
            total=40,
            code="XYZ789",
            state="NEW"
        )

        response = self.client.post(
            reverse("edit_booking_dates", kwargs={"pk": self.booking.id}),
            {
                "checkin": "2022-01-15",
                "checkout": "2022-01-17",
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No hay disponibilidad para las fechas seleccionadas")

        self.booking.refresh_from_db()
        self.assertEqual(self.booking.checkin, date(2022, 1, 10))
        self.assertEqual(self.booking.checkout, date(2022, 1, 12))

    def test_error_is_shown_when_checkout_is_not_later_than_checkin(self):
        response = self.client.post(
            reverse("edit_booking_dates", kwargs={"pk": self.booking.id}),
            {
                "checkin": "2022-01-15",
                "checkout": "2022-01-15",
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            "La fecha de salida debe ser posterior a la fecha de entrada."
        )

        self.booking.refresh_from_db()
        self.assertEqual(self.booking.checkin, date(2022, 1, 10))
        self.assertEqual(self.booking.checkout, date(2022, 1, 12))