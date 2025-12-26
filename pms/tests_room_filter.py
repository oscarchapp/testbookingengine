from django.test import TestCase
from django.urls import reverse
from pms.models import Room, RoomType

class RoomFilterTestCase(TestCase):
    
    @classmethod
    def setUpTestData(cls):
        """Configuración inicial para todas las pruebas"""
        # Crear tipo de habitación
        cls.room_type = RoomType.objects.create(
            name="Doble",
            max_guests=2,
            price=30.00
        )
        
        # Crear habitaciones de prueba
        Room.objects.create(name="Room 1.1", room_type=cls.room_type)
        Room.objects.create(name="Room 1.2", room_type=cls.room_type)
        Room.objects.create(name="Room 2.1", room_type=cls.room_type)
        Room.objects.create(name="Suite 101", room_type=cls.room_type)
    
    def test_rooms_view_status_code(self):
        """Prueba que la vista cargue correctamente"""
        response = self.client.get(reverse('rooms'))
        self.assertEqual(response.status_code, 200)
    
    def test_rooms_view_template(self):
        """Prueba que use el template correcto"""
        response = self.client.get(reverse('rooms'))
        self.assertTemplateUsed(response, 'rooms.html')
    
    def test_rooms_view_context(self):
        """Prueba que el contexto tenga las habitaciones"""
        response = self.client.get(reverse('rooms'))
        self.assertTrue('rooms' in response.context)
        self.assertTrue('search_query' in response.context)
        self.assertEqual(len(response.context['rooms']), 4)
    
    def test_filter_room_by_name(self):
        """Prueba filtro por nombre 'Room 1'"""
        response = self.client.get(reverse('rooms') + '?search=Room 1')
        
        # Verificar que solo hay 2 resultados
        rooms = response.context['rooms']
        self.assertEqual(len(rooms), 2)
        
        # Verificar nombres
        room_names = [room['name'] for room in rooms]
        self.assertIn('Room 1.1', room_names)
        self.assertIn('Room 1.2', room_names)
        self.assertNotIn('Room 2.1', room_names)
    
    def test_filter_room_by_partial_name(self):
        """Prueba filtro por parte del nombre '1.'"""
        response = self.client.get(reverse('rooms') + '?search=1.')
        self.assertEqual(len(response.context['rooms']), 2)
    
    def test_filter_room_case_insensitive(self):
        """Prueba que el filtro sea case-insensitive"""
        response_lower = self.client.get(reverse('rooms') + '?search=room')
        response_upper = self.client.get(reverse('rooms') + '?search=ROOM')
        self.assertEqual(
            len(response_lower.context['rooms']),
            len(response_upper.context['rooms'])
        )
    
    def test_filter_no_results(self):
        """Prueba búsqueda sin resultados"""
        response = self.client.get(reverse('rooms') + '?search=xyz123')
        self.assertEqual(len(response.context['rooms']), 0)
        self.assertEqual(response.context['search_query'], 'xyz123')
    
    def test_search_query_in_response(self):
        """Prueba que search_query aparezca en la respuesta HTML"""
        search_term = "Room 1"
        response = self.client.get(reverse('rooms') + f'?search={search_term}')
        self.assertContains(response, search_term)
