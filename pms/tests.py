from django.test import TestCase
from django.urls import reverse
from django.http import HttpRequest
from django.core.exceptions import ValidationError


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
        response = self.client.get(reverse("rooms_list"))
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


