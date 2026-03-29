from datetime import date

from django.test import TestCase, Client
from django.urls import reverse

from .models import Room, Room_type, Booking, Customer


class EditBookingDatesViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.room_type = Room_type.objects.create(name="Individual", price=20, max_guests=1)
        self.room = Room.objects.create(name="Room 1", room_type=self.room_type, description="")
        self.customer = Customer.objects.create(name="Test", email="test@test.com", phone="123")
        self.booking = Booking.objects.create(
            checkin=date(2025, 6, 1), checkout=date(2025, 6, 5),
            room=self.room, customer=self.customer,
            guests=1, total=80, code="AAAA1111", state="NEW"
        )

    def test_get_edit_dates_form(self):
        response = self.client.get(reverse("edit_booking_dates", args=[self.booking.id]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Editar fechas de reserva")

    def test_edit_dates_success(self):
        response = self.client.post(
            reverse("edit_booking_dates", args=[self.booking.id]),
            {"checkin": "2025-07-01", "checkout": "2025-07-03"}
        )
        self.assertRedirects(response, "/")
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.checkin, date(2025, 7, 1))
        self.assertEqual(self.booking.checkout, date(2025, 7, 3))
        # total recalculated: 2 days * 20 = 40
        self.assertEqual(self.booking.total, 40)

    def test_edit_dates_conflict_shows_error(self):
        # Another booking on the same room overlapping the new dates
        Booking.objects.create(
            checkin=date(2025, 7, 1), checkout=date(2025, 7, 5),
            room=self.room, customer=self.customer,
            guests=1, total=80, code="BBBB2222", state="NEW"
        )
        response = self.client.post(
            reverse("edit_booking_dates", args=[self.booking.id]),
            {"checkin": "2025-07-02", "checkout": "2025-07-04"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No hay disponibilidad para las fechas seleccionadas")
        # Booking unchanged
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.checkin, date(2025, 6, 1))

    def test_edit_dates_no_conflict_with_itself(self):
        # Shifting the same booking's dates slightly should not conflict with itself
        response = self.client.post(
            reverse("edit_booking_dates", args=[self.booking.id]),
            {"checkin": "2025-06-02", "checkout": "2025-06-06"}
        )
        self.assertRedirects(response, "/")
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.checkin, date(2025, 6, 2))

    def test_edit_dates_ignores_deleted_bookings(self):
        # A deleted booking on same room/dates should not block
        Booking.objects.create(
            checkin=date(2025, 7, 1), checkout=date(2025, 7, 5),
            room=self.room, customer=self.customer,
            guests=1, total=80, code="CCCC3333", state="DEL"
        )
        response = self.client.post(
            reverse("edit_booking_dates", args=[self.booking.id]),
            {"checkin": "2025-07-02", "checkout": "2025-07-04"}
        )
        self.assertRedirects(response, "/")

    def test_edit_dates_allows_adjacent_bookings(self):
        # Booking on same room ending on the day the new one starts (same-day checkout/checkin)
        Booking.objects.create(
            checkin=date(2025, 7, 1), checkout=date(2025, 7, 5),
            room=self.room, customer=self.customer,
            guests=1, total=80, code="DDDD4444", state="NEW"
        )
        response = self.client.post(
            reverse("edit_booking_dates", args=[self.booking.id]),
            {"checkin": "2025-07-05", "checkout": "2025-07-08"}
        )
        self.assertRedirects(response, "/")
