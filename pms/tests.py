from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Room, Room_type, Booking, Customer


@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class EditBookingDatesViewTest(TestCase):
    def setUp(self):
        room_type = Room_type.objects.create(name="Individual", price=20, max_guests=1)
        self.room = Room.objects.create(name="Room 1", room_type=room_type, description="")
        self.customer = Customer.objects.create(name="Test User", email="test@test.com", phone="123456789")
        self.booking = Booking.objects.create(
            checkin="2022-06-01", checkout="2022-06-05",
            room=self.room, guests=1, customer=self.customer,
            total=80, code="CODE0001", state=Booking.NEW
        )

    def test_get_renders_form(self):
        response = self.client.get(reverse("edit_booking_dates", args=[self.booking.id]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Editar fechas")

    def test_successful_date_update(self):
        response = self.client.post(
            reverse("edit_booking_dates", args=[self.booking.id]),
            {'checkin': '2022-07-01', 'checkout': '2022-07-05'}
        )
        self.assertRedirects(response, '/')
        self.booking.refresh_from_db()
        self.assertEqual(str(self.booking.checkin), '2022-07-01')
        self.assertEqual(self.booking.total, 80.0)  # 4 days * 20€

    def test_conflict_shows_error(self):
        # create a conflicting booking on the same room
        Booking.objects.create(
            checkin="2022-08-01", checkout="2022-08-10",
            room=self.room, guests=1, customer=self.customer,
            total=180, code="CODE0002", state=Booking.NEW
        )
        response = self.client.post(
            reverse("edit_booking_dates", args=[self.booking.id]),
            {'checkin': '2022-08-03', 'checkout': '2022-08-07'}
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No hay disponibilidad")

    def test_same_dates_no_conflict_with_itself(self):
        response = self.client.post(
            reverse("edit_booking_dates", args=[self.booking.id]),
            {'checkin': '2022-06-01', 'checkout': '2022-06-05'}
        )
        self.assertRedirects(response, '/')
