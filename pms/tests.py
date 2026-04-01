from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Room

@override_settings(STATICFILES_STORAGE="django.contrib.staticfiles.storage.StaticFilesStorage")
class RoomsViewFilterTests(TestCase):
    """
    Tests for the room list filter functionality.

    Static files storage is overridden per-class to avoid requiring
    collectstatic before running tests. A project-wide test settings
    file would be the cleaner long-term solution.
    """

    @classmethod
    def setUpTestData(cls):
        cls.rooms_url = reverse("rooms")

        cls.matching_room_one = Room.objects.create(name="Room 1.1")
        cls.matching_room_two = Room.objects.create(name="Room 1.2")
        cls.non_matching_room = Room.objects.create(name="Room 2.1")

    def test_rooms_page_renders_filter_form(self):
        response = self.client.get(self.rooms_url)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'method="get"', html=False)
        self.assertContains(response, 'name="name"', html=False)

    def test_rooms_page_without_name_filter_returns_all_rooms(self):
        response = self.client.get(self.rooms_url)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.matching_room_one.name)
        self.assertContains(response, self.matching_room_two.name)
        self.assertContains(response, self.non_matching_room.name)

    def test_rooms_page_filters_rooms_by_partial_name(self):
        response = self.client.get(self.rooms_url, {"name": "Room 1"})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.matching_room_one.name)
        self.assertContains(response, self.matching_room_two.name)
        self.assertNotContains(response, self.non_matching_room.name)

    def test_rooms_page_filters_rooms_case_insensitively(self):
        response = self.client.get(self.rooms_url, {"name": "room 1"})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.matching_room_one.name)
        self.assertContains(response, self.matching_room_two.name)
        self.assertNotContains(response, self.non_matching_room.name)

    def test_rooms_page_with_non_matching_name_returns_no_rooms(self):
        response = self.client.get(self.rooms_url, {"name": "Suite"})

        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, self.matching_room_one.name)
        self.assertNotContains(response, self.matching_room_two.name)
        self.assertNotContains(response, self.non_matching_room.name)

    def test_rooms_page_ignores_whitespace_only_name_filter(self):
        response = self.client.get(self.rooms_url, {"name": "   "})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.matching_room_one.name)
        self.assertContains(response, self.matching_room_two.name)
        self.assertContains(response, self.non_matching_room.name)

    def test_rooms_page_preserves_name_filter_in_form(self):
        response = self.client.get(self.rooms_url, {"name": "Room 1"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["form"]["name"].value(), "Room 1")
