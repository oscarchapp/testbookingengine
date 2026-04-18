from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Room, Room_type


@override_settings(STATICFILES_STORAGE="django.contrib.staticfiles.storage.StaticFilesStorage")
class RoomsFilterViewTests(TestCase):
	def test_filters_rooms_by_name_contains(self):
		room_type = Room_type.objects.create(name="Doble", price=30, max_guests=2)
		Room.objects.create(room_type=room_type, name="Room 1.1", description="Habitación de prueba")
		Room.objects.create(room_type=room_type, name="Room 1.2", description="Habitación de prueba")
		Room.objects.create(room_type=room_type, name="Room 2.1", description="Habitación de prueba")

		response = self.client.get(reverse("rooms"), {"name": "Room 1"})

		self.assertEqual(response.status_code, 200)
		self.assertContains(response, "Room 1.1")
		self.assertContains(response, "Room 1.2")
		self.assertNotContains(response, "Room 2.1")
