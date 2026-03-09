from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Room, Room_type


@override_settings(
    STATICFILES_STORAGE="django.contrib.staticfiles.storage.StaticFilesStorage"
)
class RoomsFilterTests(TestCase):
    def setUp(self):
        self.room_type = Room_type.objects.create(
            name="TestType",
            price=10.0,
            max_guests=2,
        )
        Room.objects.create(
            room_type=self.room_type,
            name="Room 1.1",
            description="Test room 1.1",
        )
        Room.objects.create(
            room_type=self.room_type,
            name="Room 1.2",
            description="Test room 1.2",
        )
        Room.objects.create(
            room_type=self.room_type,
            name="Room 2.1",
            description="Test room 2.1",
        )

    def test_rooms_without_filter_lists_all_rooms(self):
        url = reverse("rooms")
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Room 1.1")
        self.assertContains(resp, "Room 1.2")
        self.assertContains(resp, "Room 2.1")

    def test_rooms_filter_partial_name(self):
        url = reverse("rooms")
        resp = self.client.get(url, {"name": "Room 1"})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Room 1.1")
        self.assertContains(resp, "Room 1.2")
        self.assertNotContains(resp, "Room 2.1")

    def test_rooms_filter_is_case_insensitive(self):
        url = reverse("rooms")
        resp = self.client.get(url, {"name": "room 1"})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Room 1.1")
        self.assertContains(resp, "Room 1.2")
        self.assertNotContains(resp, "Room 2.1")

    def test_rooms_filter_empty_or_whitespace_behaves_like_no_filter(self):
        url = reverse("rooms")
        resp = self.client.get(url, {"name": "   "})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Room 1.1")
        self.assertContains(resp, "Room 1.2")
        self.assertContains(resp, "Room 2.1")
