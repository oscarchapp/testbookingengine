from django.test import TestCase
from django.urls import reverse
from django.core.exceptions import ValidationError
from unittest.mock import patch

from datetime import date, timedelta
from .models import Booking, Room, Customer, Room_type


# Create your tests here.
class CustomerModelTest(TestCase):
    def test_customer_str_returns_name(self):
        customer = Customer(name="John Doe", email="john@example.com")
        self.assertEqual(str(customer), "John Doe")

    def test_customer_valid_phone_number(self):
        customer = Customer(
            name="Alice",
            email="alice@example.com",
            phone="+34912345678"
        )
        # No se debe lanzar error al hacer full_clean()
        try:
            customer.full_clean()
        except ValidationError:
            self.fail("ValidationError raised with valid phone number.")


    def test_customer_invalid_phone_number_raises_error(self):
        customer = Customer(
            name="Bob",
            email="bob@example.com",
            phone="123-456"  # inválido
        )
        with self.assertRaises(ValidationError):
            customer.full_clean()

    def test_phone_can_be_blank(self):
        customer = Customer(
            name="Charlie",
            email="charlie@example.com",
            phone=""  # permitido por blank=True
        )
        try:
            customer.full_clean()
        except ValidationError:
            self.fail("ValidationError raised for blank phone number.")
            
            

class RoomsViewTest(TestCase):            
    
    def setUp(self):
        self.room_type = Room_type.objects.create(name="Suite")
        Room.objects.create(name="Room 1.1", room_type=self.room_type)
        Room.objects.create(name="Room 2.1", room_type=self.room_type)

    def test_rooms_view_without_filter_shows_all_rooms(self):
        response = self.client.get(reverse("rooms_list"))  # Usa tu nombre de URL real
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Room 1.1")
        self.assertContains(response, "Room 2.1")

    def test_rooms_view_with_matching_filter(self):
        response = self.client.get(reverse("rooms_list"), {'room_name': 'Room 1'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Room 1.1")
        self.assertNotContains(response, "Room 2.1")

    def test_rooms_view_with_non_matching_filter(self):
        response = self.client.get(reverse("rooms_list"), {'room_name': 'Room X'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No rooms found with that name.")
        self.assertNotContains(response, "Room 1.1")
        self.assertNotContains(response, "Room 2.1")



class WidgetsTest(TestCase):
    @patch("dashboard.views.Booking.objects")
    @patch("dashboard.views.Room.objects")
    def test_dashboard_view_renders_correct_template_and_context(self, mock_room_objects, mock_booking_objects):
        mock_booking_objects.filter.return_value.exclude.return_value.values.return_value.count.return_value = 3
        mock_booking_objects.filter.return_value.exclude.return_value.aggregate.return_value = {'total__sum': 500}
        mock_booking_objects.filter.return_value.exclude.return_value.values.return_value.distinct.return_value.count.return_value = 2
        mock_room_objects.count.return_value = 4

        response = self.client.get(reverse("dashboard"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "dashboard.html")

        dashboard = response.context["dashboard"]
        self.assertIn("new_bookings", dashboard)
        self.assertIn("incoming_guests", dashboard)
        self.assertIn("outcoming_guests", dashboard)
        self.assertIn("invoiced", dashboard)
        self.assertIn("percentage_occupation", dashboard)

        self.assertEqual(dashboard["new_bookings"], 3)
        self.assertEqual(dashboard["percentage_occupation"], 50.0)



class EditBookingDateViewTest(TestCase):
    def setUp(self):
        self.room = Room.objects.create(name="Deluxe", description="Room with view")
        self.customer = Customer.objects.create(name="Juan", email="juan@mail.com")

        self.booking = Booking.objects.create(
            checkin=date.today(),
            checkout=date.today() + timedelta(days=2),
            room=self.room,
            guests=2,
            customer=self.customer,
            total=200.0,
            code="ABC123"
        )

        # Otra reserva para validar disponibilidad
        self.other_booking = Booking.objects.create(
            checkin=date.today() + timedelta(days=5),
            checkout=date.today() + timedelta(days=7),
            room=self.room,
            guests=2,
            customer=self.customer,
            total=200.0,
            code="XYZ456"
        )

        self.url = reverse("edit_booking_date", args=[self.booking.id])

    def test_get_edit_booking_date(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Editar fecha de reserva")
        self.assertIn("edit_booking_date_form", response.context)
        self.assertEqual(response.context["total_days"], 2)

    def test_post_edit_booking_valid_dates(self):
        new_checkin = date.today() + timedelta(days=10)
        new_checkout = date.today() + timedelta(days=13)

        response = self.client.post(self.url, {
            "booking-checkin": new_checkin,
            "booking-checkout": new_checkout
        })

        # Redirige al home
        self.assertEqual(response.status_code, 302)

        self.booking.refresh_from_db()
        self.assertEqual(self.booking.checkin, new_checkin)
        self.assertEqual(self.booking.checkout, new_checkout)

    def test_post_edit_booking_conflicting_dates(self):
        # Intenta cambiar las fechas a un rango que se cruza con other_booking
        new_checkin = self.other_booking.checkin
        new_checkout = self.other_booking.checkout

        response = self.client.post(self.url, {
            "booking-checkin": new_checkin,
            "booking-checkout": new_checkout
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No hay disponibilidad para las fechas seleccionadas")

        # Las fechas no deberían haber cambiado
        self.booking.refresh_from_db()
        self.assertNotEqual(self.booking.checkin, new_checkin)

    def test_edit_booking_not_found(self):
        response = self.client.get(reverse("edit_booking_date", args=[9999]))
        self.assertEqual(response.status_code, 302)

