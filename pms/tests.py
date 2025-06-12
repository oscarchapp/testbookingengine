from django.test import TestCase, Client
from django.urls import reverse
from pms.models import Room, Room_type


class RoomsViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.room_type = Room_type.objects.create(
            name='Simple',
            price=100.0,
            max_guests=2
        )
        self.room = Room.objects.create(
            name='Room 1.1',
            room_type=self.room_type,
            description='Habitación de prueba'
        )

    def test_rooms_view_shows_rooms(self):
        """
        Verifica que la vista de habitaciones responde y muestra habitaciones existentes.
        """
        response = self.client.get(reverse('rooms'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Room 1.1')
        self.assertContains(response, 'Simple')

    def test_rooms_views_filter_by_name(self):
        """
        Verifica que la búsqueda por nombre funciona correctamente.
        """
        response = self.client.get(reverse('rooms'),{ 'q': 'Room 1.1'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Room 1.1')
    
    def test_rooms_views_filter_by_type(self):
        """
        Verifica que la búsqueda por tipo de habitación funciona correctamente.
        """
        response = self.client.get(reverse('rooms'),{ 'q': 'Simple'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Room 1.1')

    def test_rooms_views_no_results(self):
        """
        Verifica que la búsqueda no encuentre resultados.
        """
        response = self.client.get(reverse('rooms'),{ 'q': 'NoExiste'})
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, 'Room 1.1')
        self.assertContains(response, 'No se encontraron habitaciones')
        
    def test_rooms_views_case_insensitive_search(self):
        """
        Verifica que la búsqueda distinga entre mayúsculas y minúsculas.
        """
        response = self.client.get(reverse('rooms'), { 'q': 'room 1.1' }) 
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Room 1.1')

    def test_rooms_view_multiple_rooms(self):
        """
        Verifica que la vista muestre todas las habitaciones existentes.
        """
        Room.objects.create(name='Room 2.2', room_type=self.room_type, description='Otra habitación')
        response = self.client.get(reverse('rooms'))
        self.assertContains(response, 'Room 1.1')
        self.assertContains(response, 'Room 2.2')
    
    def test_rooms_view_does_not_create_on_get(self):
        """
        Verifica que la vista no cree habitaciones al hacer una solicitud GET.
        """
        initial_count = Room.objects.count()
        self.client.get(reverse('rooms'))
        self.assertEqual(Room.objects.count(), initial_count) 

