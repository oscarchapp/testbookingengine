from django.test import TestCase, Client
from django.urls import reverse


# Testeo de vistas buscador de habitaciones
class RoomSearchViewTest(TestCase):
    
    def setUp(self):
        self.client = Client()
        
    def test_room_search_get_method(self):
        response = self.client.get('/search/room/')
        self.assertIn(response.status_code, [200, 302])
        
    def test_room_search_post_method(self):
        search_data = {
            'checkin': '2024-12-10',
            'checkout': '2024-12-12',
            'guests': '2'
        }
        response = self.client.post('/search/room/', search_data)
        self.assertIn(response.status_code, [200, 302, 400])  

    def test_room_search_url_name_works(self):
        url = reverse('search')
        self.assertEqual(url, '/search/room/')


class RoomFilterTestCase(TestCase):
    
    def setUp(self):
        """Configurar datos de prueba"""
        from .models import Room, Room_type
        
        self.client = Client()
        
        self.room_type_individual = Room_type.objects.create(
            name="Individual",
            price=20.0,
            max_guests=1
        )
        
        self.room_type_doble = Room_type.objects.create(
            name="Doble",
            price=30.0,
            max_guests=2
        )
        
        self.room1 = Room.objects.create(
            room_type=self.room_type_individual,
            name="Room 1.1",
            description="Habitación individual 1.1"
        )
        
        self.room2 = Room.objects.create(
            room_type=self.room_type_individual,
            name="Room 1.2",
            description="Habitación individual 1.2"
        )
        
        self.room3 = Room.objects.create(
            room_type=self.room_type_doble,
            name="Room 2.1",
            description="Habitación doble 2.1"
        )
        
        self.room4 = Room.objects.create(
            room_type=self.room_type_doble,
            name="Suite Executive",
            description="Suite ejecutiva"
        )
    
    def test_rooms_view_without_filter(self):
        response = self.client.get(reverse('rooms'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['rooms']), 4)
        self.assertEqual(response.context['room_filter'], '')
    
    def test_rooms_view_with_filter_room_1(self):
        response = self.client.get(reverse('rooms'), {'room_filter': 'Room 1'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['rooms']), 2)
        self.assertEqual(response.context['room_filter'], 'Room 1')
        
        room_names = [room['name'] for room in response.context['rooms']]
        self.assertIn('Room 1.1', room_names)
        self.assertIn('Room 1.2', room_names)
        self.assertNotIn('Room 2.1', room_names)
        self.assertNotIn('Suite Executive', room_names)
    
    def test_rooms_view_with_filter_suite(self):
        response = self.client.get(reverse('rooms'), {'room_filter': 'Suite'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['rooms']), 1)
        self.assertEqual(response.context['room_filter'], 'Suite')
        
        room_names = [room['name'] for room in response.context['rooms']]
        self.assertIn('Suite Executive', room_names)
    
    def test_rooms_view_with_filter_no_results(self):
        response = self.client.get(reverse('rooms'), {'room_filter': 'NoExiste'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['rooms']), 0)
        self.assertEqual(response.context['room_filter'], 'NoExiste')
    
    def test_rooms_view_filter_case_insensitive(self):
        response = self.client.get(reverse('rooms'), {'room_filter': 'room 1'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['rooms']), 2)
        
        room_names = [room['name'] for room in response.context['rooms']]
        self.assertIn('Room 1.1', room_names)
        self.assertIn('Room 1.2', room_names)
        
    def test_rooms_url_name_works(self):
        url = reverse('rooms')
        self.assertEqual(url, '/rooms/')
