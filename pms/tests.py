from django.test import TestCase, Client, override_settings
from django.urls import reverse
from .models import Room, Room_type

@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class RoomFilterTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.room_type = Room_type.objects.create(name="Standard", price=50.0, max_guests=2)
        
        # Datos realistas para probar filtrado por bloques/pisos
        # Bloque 1
        Room.objects.create(name="Room 1.0", room_type=self.room_type)
        Room.objects.create(name="Room 1.1", room_type=self.room_type)
        Room.objects.create(name="Room 1.2", room_type=self.room_type)
        
        # Bloque 2
        Room.objects.create(name="Room 2.0", room_type=self.room_type)
        Room.objects.create(name="Room 2.1", room_type=self.room_type)

    def test_search_group_match(self):
        """Prueba búsqueda de grupo: 'Room 1' debe traer 1.0, 1.1 y 1.2"""
        response = self.client.get('/rooms/search/?q=Room 1')
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        # Debe encontrar las 3 del grupo 1
        self.assertEqual(len(data['results']), 3)
        
        names = [r['name'] for r in data['results']]
        self.assertIn("Room 1.0", names)
        self.assertIn("Room 1.1", names)
        self.assertIn("Room 1.2", names)
        
        # Y asegurar que NO trae las del grupo 2
        self.assertNotIn("Room 2.0", names)

    def test_search_exact_match(self):
        """Prueba búsqueda específica: 'Room 2.0' debe traer solo esa"""
        response = self.client.get('/rooms/search/?q=Room 2.0')
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertEqual(len(data['results']), 1)
        self.assertEqual(data['results'][0]['name'], "Room 2.0")

    def test_search_no_match(self):
        """Prueba búsqueda sin resultados"""
        response = self.client.get('/rooms/search/?q=Room 3')
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertEqual(len(data['results']), 0)

    def test_search_empty(self):
        """Prueba búsqueda vacía: debe devolver TODAS (5 habitaciones)"""
        response = self.client.get('/rooms/search/?q=')
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertEqual(len(data['results']), 5)
