from django.test import TestCase
from .models import Room, Room_type

class RoomsViewTest(TestCase):
    
    def setUp(self):
        room_type = Room_type.objects.create(
            name="Simple",
            price=20,
            max_guests=1
        )
        Room.objects.create(name="Room 1.1", description="", room_type=room_type)
        Room.objects.create(name="Room 1.2", description="", room_type=room_type)
        Room.objects.create(name="Room 2.1", description="", room_type=room_type)
        
    def test_sin_filtro(self):
        response = self.client.get('/rooms/')
        self.assertEqual(len(response.context['rooms']), 3)
    
    def test_con_filtro(self):
        response = self.client.get('/rooms/?name_room=Room 1')
        self.assertEqual(len(response.context['rooms']), 2)
        
    def test_filtro_sin_resultados(self):
        response = self.client.get('/rooms/?name_room=Room 99')
        self.assertEqual(len(response.context['rooms']), 0)