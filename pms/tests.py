from django.test import TestCase, override_settings
from .models import Room, Room_type
from django.urls import reverse

# Create your tests here.

@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class RoomFilterTest(TestCase):
    def setUp(self):
        self.room_type = Room_type.objects.create(name="Doble", price=30, max_guests=2)

        Room.objects.create(name="Room 2.1", room_type=self.room_type, description="descripcion")
        Room.objects.create(name="Room 2.2", room_type=self.room_type, description="descripcion")
        Room.objects.create(name="Room 1.1", room_type=self.room_type, description="descripcion")

    """Se verifica que el numero de habitaciones devuelto es el correcto"""
    def test_filter_rooms_by_name(self):
        response = self.client.get(reverse('rooms'), {'habitaciones': 'Room 2'})
        self.assertEqual(len(response.context['rooms']), 2)
        self.assertContains(response, "Room 2.1")
        self.assertContains(response, "Room 2.2")
        self.assertNotContains(response, "Room 1.1")

    """Se verifica que no se devuelven habitaciones cuando no hay coincidencias"""
    def test_filter_no_results(self):
        response = self.client.get(reverse('rooms'), {'habitaciones': 'Room 7'})
        self.assertEqual(len(response.context['rooms']), 0)

    """Se verifica que no se distingue entre mayusculas y minusculas"""
    def test_filter_case_type(self):
        response = self.client.get(reverse('rooms'), {'habitaciones': 'room 2'})
        self.assertEqual(len(response.context['rooms']), 2)
