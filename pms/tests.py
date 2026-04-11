from django.test import TestCase, Client
from django.urls import reverse

from .models import Booking, Customer, Room, Room_type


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


class DashboardOccupancyTest(TestCase):
    """Tests for the occupancy rate widget in the Dashboard."""

    @classmethod
    def setUpTestData(cls):
        room_type = Room_type.objects.create(name="Estándar", price=100.0, max_guests=2)
        customer = Customer.objects.create(name="Ana García", email="ana@example.com", phone="600000000")

        cls.room1 = Room.objects.create(name="Hab 101", description="", room_type=room_type)
        cls.room2 = Room.objects.create(name="Hab 102", description="", room_type=room_type)
        cls.room3 = Room.objects.create(name="Hab 103", description="", room_type=room_type)
        cls.room4 = Room.objects.create(name="Hab 104", description="", room_type=room_type)

        # 3 active bookings (NEW), 1 cancelled (DEL)
        for room in [cls.room1, cls.room2, cls.room3]:
            Booking.objects.create(
                checkin="2026-05-01",
                checkout="2026-05-05",
                room=room,
                guests=1,
                customer=customer,
                total=400.0,
                code=f"TST{room.id:05d}",
                state=Booking.NEW,
            )
        Booking.objects.create(
            checkin="2026-05-01",
            checkout="2026-05-05",
            room=cls.room4,
            guests=1,
            customer=customer,
            total=400.0,
            code="TSTDEL01",
            state=Booking.DELETED,
        )

    def setUp(self):
        self.client = Client()
        self.url = reverse("dashboard")

    def test_dashboard_returns_200(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)

    def test_occupancy_rate_calculation(self):
        # 3 NEW bookings / 4 rooms * 100 = 75%
        response = self.client.get(self.url)
        self.assertEqual(response.context["dashboard"]["occupancy_rate"], 75)

    def test_cancelled_bookings_excluded_from_occupancy(self):
        # The DEL booking must not count towards occupancy
        response = self.client.get(self.url)
        self.assertLess(response.context["dashboard"]["occupancy_rate"], 100)

    def test_occupancy_rate_in_template(self):
        response = self.client.get(self.url)
        self.assertContains(response, "75%")

    def test_occupancy_zero_when_no_rooms(self):
        # Temporarily wipe rooms to test division-by-zero guard
        Room.objects.all().delete()
        response = self.client.get(self.url)
        self.assertEqual(response.context["dashboard"]["occupancy_rate"], 0)

    def test_occupancy_100_when_all_rooms_booked(self):
        Booking.objects.filter(state=Booking.DELETED).update(state=Booking.NEW)
        response = self.client.get(self.url)
        self.assertEqual(response.context["dashboard"]["occupancy_rate"], 100)


