from datetime import date, timedelta

from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Booking, Customer, Room, Room_type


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


@override_settings(STATICFILES_STORAGE="django.contrib.staticfiles.storage.StaticFilesStorage")
class DashboardViewTests(TestCase):
	def test_dashboard_includes_occupancy_percentage(self):
		room_type = Room_type.objects.create(name="Doble", price=30, max_guests=2)
		rooms = [
			Room.objects.create(room_type=room_type, name=f"Room 1.{index}", description="Habitación de prueba")
			for index in range(1, 5)
		]
		customer = Customer.objects.create(name="Cliente Test", email="test@example.com", phone="600000000")
		today = date.today()

		Booking.objects.create(
			state=Booking.NEW,
			checkin=today + timedelta(days=1),
			checkout=today + timedelta(days=3),
			room=rooms[0],
			guests=1,
			customer=customer,
			total=60,
			code="ABC10001",
		)
		Booking.objects.create(
			state=Booking.NEW,
			checkin=today + timedelta(days=2),
			checkout=today + timedelta(days=4),
			room=rooms[1],
			guests=1,
			customer=customer,
			total=60,
			code="ABC10002",
		)
		Booking.objects.create(
			state=Booking.DELETED,
			checkin=today + timedelta(days=3),
			checkout=today + timedelta(days=5),
			room=rooms[2],
			guests=1,
			customer=customer,
			total=60,
			code="ABC10003",
		)

		response = self.client.get(reverse("dashboard"))

		self.assertEqual(response.status_code, 200)
		self.assertIn("occupancy_percentage", response.context["dashboard"])
		self.assertEqual(response.context["dashboard"]["occupancy_percentage"], 50)
		self.assertContains(response, "% ocupación")
