from django.test import TestCase, Client
from django.urls import reverse

from .models import Room, Room_type


class RoomsViewSearchTest(TestCase):
    """Tests for the room list search filter (GET ?q=)."""

    @classmethod
    def setUpTestData(cls):
        room_type = Room_type.objects.create(name="Estándar", price=80.0, max_guests=2)
        Room.objects.create(name="Habitación 101", description="Vista al jardín", room_type=room_type)
        Room.objects.create(name="Habitación 202", description="Vista a la piscina", room_type=room_type)
        Room.objects.create(name="Suite Presidencial", description="Planta ática", room_type=room_type)

    def setUp(self):
        self.client = Client()
        self.url = reverse("rooms")

    # --- baseline ---

    def test_returns_200(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)

    def test_no_query_returns_all_rooms(self):
        response = self.client.get(self.url)
        self.assertEqual(len(response.context["rooms"]), 3)

    def test_empty_query_string_returns_all_rooms(self):
        response = self.client.get(self.url, {"q": ""})
        self.assertEqual(len(response.context["rooms"]), 3)

    def test_whitespace_only_query_returns_all_rooms(self):
        """Strips whitespace so '   ' is treated as no query."""
        response = self.client.get(self.url, {"q": "   "})
        self.assertEqual(len(response.context["rooms"]), 3)

    # --- filtering ---

    def test_search_returns_matching_rooms(self):
        response = self.client.get(self.url, {"q": "Habitación"})
        rooms = list(response.context["rooms"])
        self.assertEqual(len(rooms), 2)
        self.assertTrue(all("Habitación" in r["name"] for r in rooms))

    def test_search_partial_match(self):
        response = self.client.get(self.url, {"q": "101"})
        rooms = list(response.context["rooms"])
        self.assertEqual(len(rooms), 1)
        self.assertEqual(rooms[0]["name"], "Habitación 101")

    def test_search_no_results(self):
        response = self.client.get(self.url, {"q": "xyzabc"})
        rooms = list(response.context["rooms"])
        self.assertEqual(len(rooms), 0)

    # --- case insensitivity ---

    def test_search_is_case_insensitive_lowercase(self):
        response = self.client.get(self.url, {"q": "suite"})
        rooms = list(response.context["rooms"])
        self.assertEqual(len(rooms), 1)
        self.assertEqual(rooms[0]["name"], "Suite Presidencial")

    def test_search_is_case_insensitive_uppercase_ascii(self):
        # SQLite's LIKE only case-folds ASCII characters; use an ASCII-safe term.
        response = self.client.get(self.url, {"q": "SUITE"})
        rooms = list(response.context["rooms"])
        self.assertEqual(len(rooms), 1)
        self.assertEqual(rooms[0]["name"], "Suite Presidencial")

    # --- context ---

    def test_query_term_preserved_in_context(self):
        response = self.client.get(self.url, {"q": "Suite"})
        self.assertEqual(response.context["query"], "Suite")

    def test_empty_query_context_is_empty_string(self):
        response = self.client.get(self.url)
        self.assertEqual(response.context["query"], "")

    # --- ordering ---

    def test_results_ordered_by_name(self):
        response = self.client.get(self.url)
        names = [r["name"] for r in response.context["rooms"]]
        self.assertEqual(names, sorted(names))

