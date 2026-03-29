from django.test import TestCase, Client
from django.urls import reverse

from .models import Room, Room_type


class RoomsViewFilterTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.room_type = Room_type.objects.create(name="Individual", price=20, max_guests=1)
        Room.objects.create(name="Room 1.1", room_type=self.room_type, description="")
        Room.objects.create(name="Room 1.2", room_type=self.room_type, description="")
        Room.objects.create(name="Room 2.1", room_type=self.room_type, description="")

    def test_rooms_list_shows_all_rooms(self):
        response = self.client.get(reverse("rooms"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["rooms"]), 3)

    def test_filter_by_name_contains(self):
        response = self.client.get(reverse("rooms"), {"name": "Room 1"})
        self.assertEqual(response.status_code, 200)
        rooms = response.context["rooms"]
        self.assertEqual(len(rooms), 2)
        names = [r["name"] for r in rooms]
        self.assertIn("Room 1.1", names)
        self.assertIn("Room 1.2", names)
        self.assertNotIn("Room 2.1", names)

    def test_filter_is_case_insensitive(self):
        response = self.client.get(reverse("rooms"), {"name": "room 1"})
        self.assertEqual(len(response.context["rooms"]), 2)

    def test_filter_no_results(self):
        response = self.client.get(reverse("rooms"), {"name": "Room 9"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["rooms"]), 0)

    def test_empty_filter_returns_all(self):
        response = self.client.get(reverse("rooms"), {"name": ""})
        self.assertEqual(len(response.context["rooms"]), 3)

    def test_search_query_in_context(self):
        response = self.client.get(reverse("rooms"), {"name": "Room 1"})
        self.assertEqual(response.context["search_query"], "Room 1")
