from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Room, Room_type

# Override WhiteNoise manifest storage so tests don't require collectstatic
PLAIN_STORAGE = "django.contrib.staticfiles.storage.StaticFilesStorage"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def make_room_type(name="Individual", price=20.0, max_guests=1):
    return Room_type.objects.create(name=name, price=price, max_guests=max_guests)


def make_room(room_type, name="Room 1.1", description=""):
    return Room.objects.create(room_type=room_type, name=name, description=description)


# ---------------------------------------------------------------------------
# Task 1 — Room name filter
# ---------------------------------------------------------------------------

@override_settings(STATICFILES_STORAGE=PLAIN_STORAGE)
class RoomsViewFilterTest(TestCase):
    def setUp(self):
        # self.client is provided automatically by TestCase — no need to instantiate it
        self.url = reverse("rooms")
        rt = make_room_type()
        make_room(rt, name="Room 1.1")
        make_room(rt, name="Room 1.2")
        make_room(rt, name="Room 2.1")

    def test_no_filter_returns_all_rooms(self):
        """Without a search term every room is listed."""
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["rooms"]), 3)

    def test_filter_returns_only_matching_rooms(self):
        """Searching 'Room 1' returns exactly Room 1.1 and Room 1.2 — no more, no less."""
        response = self.client.get(self.url, {"name": "Room 1"})
        names = [r["name"] for r in response.context["rooms"]]
        self.assertEqual(len(names), 2)
        self.assertIn("Room 1.1", names)
        self.assertIn("Room 1.2", names)
        self.assertNotIn("Room 2.1", names)

    def test_filter_is_case_insensitive(self):
        """Search must be case-insensitive (icontains)."""
        response = self.client.get(self.url, {"name": "room 1"})
        names = [r["name"] for r in response.context["rooms"]]
        self.assertEqual(len(names), 2)
        self.assertIn("Room 1.1", names)
        self.assertIn("Room 1.2", names)

    def test_filter_ignores_surrounding_whitespace(self):
        """Leading/trailing spaces in the search term are stripped before filtering."""
        response = self.client.get(self.url, {"name": "  Room 1  "})
        names = [r["name"] for r in response.context["rooms"]]
        self.assertEqual(len(names), 2)

    def test_filter_returns_empty_when_no_match(self):
        """A search term with no matching rooms returns an empty list."""
        response = self.client.get(self.url, {"name": "Penthouse"})
        self.assertEqual(len(response.context["rooms"]), 0)

    def test_results_are_ordered_by_name(self):
        """Rooms are returned in alphabetical order regardless of insertion order."""
        response = self.client.get(self.url)
        names = [r["name"] for r in response.context["rooms"]]
        self.assertEqual(names, sorted(names))

    def test_filter_value_preserved_in_context(self):
        """The view echoes the search term back so the input stays filled."""
        response = self.client.get(self.url, {"name": "Room 1"})
        self.assertEqual(response.context["name_filter"], "Room 1")
