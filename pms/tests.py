from django.test import TestCase, Client, override_settings
from django.urls import reverse

from .models import Room, Room_type


@override_settings(STATICFILES_STORAGE="django.contrib.staticfiles.storage.StaticFilesStorage")
class RoomsViewFilterTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.url = reverse("rooms")
        room_type = Room_type.objects.create(name="Standard", price=100.0, max_guests=2)
        Room.objects.create(name="Room 1.1", description="", room_type=room_type)
        Room.objects.create(name="Room 1.2", description="", room_type=room_type)
        Room.objects.create(name="Room 2.1", description="", room_type=room_type)

    def test_no_filter_returns_all_rooms(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        rooms = list(response.context["rooms"])
        self.assertEqual(len(rooms), 3)

    def test_filter_by_partial_name_matches_correctly(self):
        response = self.client.get(self.url, {"search": "Room 1"})
        self.assertEqual(response.status_code, 200)
        names = [r["name"] for r in response.context["rooms"]]
        self.assertIn("Room 1.1", names)
        self.assertIn("Room 1.2", names)
        self.assertNotIn("Room 2.1", names)

    def test_filter_is_case_insensitive(self):
        response = self.client.get(self.url, {"search": "room 1"})
        names = [r["name"] for r in response.context["rooms"]]
        self.assertIn("Room 1.1", names)
        self.assertIn("Room 1.2", names)
        self.assertNotIn("Room 2.1", names)

    def test_filter_no_results(self):
        response = self.client.get(self.url, {"search": "Suite"})
        rooms = list(response.context["rooms"])
        self.assertEqual(len(rooms), 0)

    def test_filter_exact_name(self):
        response = self.client.get(self.url, {"search": "Room 1.1"})
        names = [r["name"] for r in response.context["rooms"]]
        self.assertEqual(names, ["Room 1.1"])

    def test_search_value_passed_to_context(self):
        response = self.client.get(self.url, {"search": "Room 1"})
        self.assertEqual(response.context["search"], "Room 1")

    def test_empty_search_param_returns_all_rooms(self):
        response = self.client.get(self.url, {"search": ""})
        rooms = list(response.context["rooms"])
        self.assertEqual(len(rooms), 3)

    def test_form_renders_with_search_value(self):
        response = self.client.get(self.url, {"search": "Room 1"})
        self.assertContains(response, 'value="Room 1"')
