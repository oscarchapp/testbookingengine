from django.test import TestCase, override_settings
from django.urls import reverse
from ..models import Room, Room_type


@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class RoomsViewTest(TestCase):

    def setUp(self):
        room_type = Room_type.objects.create(name="Suite", price=100, max_guests=2)
        Room.objects.create(name="Room 1.1", description="", room_type=room_type)
        Room.objects.create(name="Room 1.2", description="", room_type=room_type)
        Room.objects.create(name="Room 2.1", description="", room_type=room_type)

    def test_rooms_page_loads(self):
        response = self.client.get(reverse("rooms"))
        self.assertEqual(response.status_code, 200)

    def test_all_rooms_appear_in_context(self):
        response = self.client.get(reverse("rooms"))
        self.assertEqual(len(response.context["rooms"]), 3)

    def test_room_names_in_response(self):
        response = self.client.get(reverse("rooms"))
        self.assertContains(response, "Room 1.1")
        self.assertContains(response, "Room 2.1")

    def test_data_search_attribute_rendered(self):
        """El atributo data-search debe estar presente para que el JS funcione"""
        response = self.client.get(reverse("rooms"))
        self.assertContains(response, 'data-search="Room 1.1')
