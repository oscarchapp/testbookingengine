from django.test import TestCase, override_settings
from django.urls import reverse

from pms.models import Room_type, Room


# Create your tests here.
@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class RoomsViewTest(TestCase):
    def setUp(self):
        room_type = Room_type.objects.create(
            name="Single",
            max_guests=1,
            price=20
        )

        Room.objects.create(name="Room 1.1", room_type=room_type)
        Room.objects.create(name="Room 1.2", room_type=room_type)
        Room.objects.create(name="Room 2.1", room_type=room_type)

    def test_rooms_can_be_filtered_by_name(self):
        response = self.client.get(reverse("rooms"), {"name": "Room 1"})

        self.assertContains(response, "Room 1.1")
        self.assertContains(response, "Room 1.2")
        self.assertNotContains(response, "Room 2.1")