from django.test import TestCase
from django.urls import reverse
from .models import Room, Room_type


# Create your tests here.
class RoomListViewTests(TestCase):
    def setUp(self):
        self.room_type = Room_type.objects.create(
            name="Individual", price=10.0, max_guests=10
        )
        self.rooms = Room.objects.bulk_create(
            [
                Room(name="Room 1.1", room_type=self.room_type),
                Room(name="Room 1.2", room_type=self.room_type),
                Room(name="Room 2.1", room_type=self.room_type),
            ]
        )

    def test_it_status_code_200_when_not_exist_filter(self):
        response = self.client.get(reverse("rooms"))
        self.assertEqual(response.status_code, 200)

    def test_it_status_code_200_when_exist_filter(self):
        response = self.client.get(reverse("rooms"), {"name": "Room 1"})
        self.assertEqual(response.status_code, 200)

    def test_it_expected_data(self):
        response = self.client.get(reverse("rooms"))
        self.assertEqual(response.status_code, 200)

        rooms_context = response.context["rooms"]
        first_room_dict = rooms_context[0]
        first_room_obj = self.rooms[0]

        self.assertEqual(first_room_dict["name"], first_room_obj.name)
        self.assertEqual(first_room_dict["id"], first_room_obj.id)
        self.assertEqual(
            first_room_dict["room_type__name"], first_room_obj.room_type.name
        )

    def test_it_render_all_views_when_no_exists_filters(self):
        response = self.client.get(reverse("rooms"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.rooms[0])
        self.assertContains(response, self.rooms[1])
        self.assertContains(response, self.rooms[2])

    def test_it_render_specific_filters_when_exist_filter(self):
        response = self.client.get(reverse("rooms"), {"name": "Room 1"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.rooms[0])
        self.assertContains(response, self.rooms[1])
        self.assertNotContains(response, self.rooms[2])

    def test_it_not_render_when_not_found_rooms(self):
        response = self.client.get(reverse("rooms"), {"name": "unexist filter"})
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, self.rooms[0])
        self.assertNotContains(response, self.rooms[1])
        self.assertNotContains(response, self.rooms[2])
        self.assertContains(response, "No se encontraron habitaciones.")

    def test_filter_is_case_insensitive(self):
        response = self.client.get(reverse("rooms"), {"name": "room 1.1"})
        self.assertContains(response, self.rooms[0].name)

    def test_filter_strips_whitespace(self):
        response = self.client.get(reverse("rooms"), {"name": "  Room 1.1  "})
        self.assertContains(response, self.rooms[0].name)
