from django.test import TestCase
from django.urls import reverse
from django.contrib.messages import get_messages

from .models import Room, Room_type, Booking, Customer

from datetime import date, timedelta

from .forms import EditBookingDetailForm

from unittest.mock import patch


class EditBookingDetailViewGetTests(TestCase):

    def setUp(self):
        self.room_type = Room_type.objects.create(
            name="Individual", price=10.0, max_guests=10
        )

        self.customer = Customer.objects.create(
            name="John Doe", email="john@example.com", phone="123456789"
        )

        self.rooms = Room.objects.bulk_create(
            [
                Room(name="Room 1.1", room_type=self.room_type),
                Room(name="Room 1.2", room_type=self.room_type),
                Room(name="Room 2.1", room_type=self.room_type),
                Room(name="Room 2.2", room_type=self.room_type),
            ]
        )

        self.booking = Booking.objects.create(
            room=self.rooms[0],
            checkin=date.today(),
            checkout=date.today() + timedelta(days=1),
            total=40.0,
            created=date.today(),
            customer=self.customer,
            state="NEW",
            guests=2,
        )

    def test_return_status_code_200(self):
        response = self.client.get(
            reverse("edit_booking_detail", args=[self.booking.id])
        )
        self.assertEqual(response.status_code, 200)

    def test_get_booking_detail_view_renders_correct_template(self):
        url = reverse("edit_booking_detail", args=[self.booking.id])
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "edit_booking_detail.html")
        self.assertIn("form", response.context)
        self.assertIn("booking", response.context)
        self.assertIsInstance(response.context["form"], EditBookingDetailForm)
        self.assertEqual(response.context["booking"], self.booking)

    def test_get_nonexistent_booking_returns_404(self):
        non_existent_pk = self.booking.id + 1
        url = reverse("edit_booking_detail", args=[non_existent_pk])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)


class EditBookingDetailViewPostTests(TestCase):
    def setUp(self):
        self.room_type = Room_type.objects.create(
            name="Individual", price=10.0, max_guests=10
        )

        self.customer = Customer.objects.create(
            name="John Doe", email="john@example.com", phone="123456789"
        )

        self.rooms = Room.objects.bulk_create(
            [
                Room(name="Room 1.1", room_type=self.room_type),
                Room(name="Room 1.2", room_type=self.room_type),
                Room(name="Room 2.1", room_type=self.room_type),
                Room(name="Room 2.2", room_type=self.room_type),
            ]
        )

        self.booking = Booking.objects.create(
            room=self.rooms[0],
            checkin=date.today(),
            checkout=date.today() + timedelta(days=1),
            total=40.0,
            created=date.today(),
            customer=self.customer,
            state="NEW",
            guests=2,
        )
        self.url = reverse("edit_booking_detail", args=[self.booking.id])

    def test_post_valid_data_updates_booking_and_redirects(self):
        new_checkin = date.today() + timedelta(days=1)
        new_checkout = new_checkin + timedelta(days=3)
        data = {
            "booking-checkin": new_checkin,
            "booking-checkout": new_checkout,
            "booking-guests": 1,
            "booking-customer": self.customer.id,
            "booking-room": self.rooms[0].id,
            "booking-state": "NEW",
        }

        response = self.client.post(self.url, data, follow=True)

        self.booking.refresh_from_db()
        expected_total = 3 * self.room_type.price

        self.assertEqual(response.status_code, 200)
        self.assertRedirects(response, "/")
        self.assertEqual(self.booking.checkin, new_checkin)
        self.assertEqual(self.booking.checkout, new_checkout)
        self.assertEqual(self.booking.total, expected_total)

        messages = list(get_messages(response.wsgi_request))
        self.assertTrue(
            any("se ha actualizado correctamente" in str(m) for m in messages)
        )

    def test_post_invalid_data_rerenders_form_with_error(self):
        invalid_data = {
            "booking-checkin": "",
            "booking-checkout": "",
            "booking-guests": "",
            "booking-customer": "",
            "booking-room": "",
            "booking-state": "",
        }

        response = self.client.post(self.url, invalid_data)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "edit_booking_detail.html")

        messages = list(get_messages(response.wsgi_request))
        self.assertTrue(any("Error al actualizar" in str(m) for m in messages))

    @patch("pms.views.Booking.save")
    def test_post_valid_data_but_exception_in_try_shows_error(self, mock_save):
        mock_save.side_effect = Exception("Simulando excepción en save()")

        new_checkin = date.today() + timedelta(days=1)
        new_checkout = new_checkin + timedelta(days=2)

        data = {
            "booking-checkin": new_checkin,
            "booking-checkout": new_checkout,
            "booking-guests": 1,
            "booking-customer": self.customer.id,
            "booking-room": self.rooms[0].id,
            "booking-state": "NEW",
        }

        response = self.client.post(self.url, data)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "edit_booking_detail.html")

        messages = list(get_messages(response.wsgi_request))
        self.assertTrue(
            any("No se ha podido actualizar correctamente" in str(m) for m in messages)
        )
