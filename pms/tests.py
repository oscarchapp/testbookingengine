from django.test import TestCase
from django.urls import reverse
from django.core.exceptions import ValidationError
from unittest.mock import patch

from models import Customer, Room, RoomType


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
        self.room_type = RoomType.objects.create(name="Suite")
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




