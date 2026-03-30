from django.test import TestCase, Client
from django.urls import reverse
from .models import Room, Room_type
from .forms import RoomFilterForm


class RoomFilterFormTests(TestCase):
    """Test cases for RoomFilterForm"""
    
    def test_form_field_search_is_optional(self):
        """Test that search field is not required"""
        form = RoomFilterForm(data={'search': ''})
        self.assertTrue(form.is_valid())
    
    def test_form_with_valid_search_query(self):
        """Test form with valid search query"""
        form = RoomFilterForm(data={'search': 'Room 1'})
        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data['search'], 'Room 1')


class RoomsViewFilterTests(TestCase):
    """Test cases for RoomsView filtering functionality"""
    
    @classmethod
    def setUpTestData(cls):
        """Set up test data for all test methods"""
        # Create room types
        cls.room_type_individual = Room_type.objects.create(
            name='Individual',
            price=20.0,
            max_guests=1
        )
        cls.room_type_doble = Room_type.objects.create(
            name='Doble',
            price=30.0,
            max_guests=2
        )
        
        # Create test rooms
        cls.room_1_1 = Room.objects.create(
            name='Room 1.1',
            description='Habitación individual 1.1',
            room_type=cls.room_type_individual
        )
        cls.room_1_2 = Room.objects.create(
            name='Room 1.2',
            description='Habitación individual 1.2',
            room_type=cls.room_type_individual
        )
        cls.room_2_1 = Room.objects.create(
            name='Room 2.1',
            description='Habitación doble 2.1',
            room_type=cls.room_type_doble
        )
        cls.room_2_2 = Room.objects.create(
            name='Room 2.2',
            description='Habitación doble 2.2',
            room_type=cls.room_type_doble
        )
        cls.room_3_1 = Room.objects.create(
            name='Room 3.1',
            description='Habitación individual 3.1',
            room_type=cls.room_type_individual
        )
    
    def setUp(self):
        """Set up test client"""
        self.client = Client()
        self.url = reverse('rooms')
    
    def test_rooms_view_without_filter_shows_all_rooms(self):
        """Test that without filter all rooms are displayed"""
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['rooms']), 5)
        self.assertContains(response, 'Room 1.1')
        self.assertContains(response, 'Room 2.1')
        self.assertContains(response, 'Room 3.1')
    
    def test_rooms_view_with_exact_search(self):
        """Test exact room name search"""
        response = self.client.get(self.url, {'search': 'Room 1.1'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['rooms']), 1)
        self.assertContains(response, 'Room 1.1')
        self.assertNotContains(response, 'Room 2.1')
    
    def test_rooms_view_with_partial_search(self):
        """Test partial room name search (e.g., 'Room 1' returns 'Room 1.1' and 'Room 1.2')"""
        response = self.client.get(self.url, {'search': 'Room 1'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['rooms']), 2)
        self.assertContains(response, 'Room 1.1')
        self.assertContains(response, 'Room 1.2')
        self.assertNotContains(response, 'Room 2.1')
    
    def test_rooms_view_with_no_results(self):
        """Test search with no matching rooms"""
        response = self.client.get(self.url, {'search': 'NonExistent'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['rooms']), 0)
        self.assertContains(response, 'No se encontraron habitaciones')
    
    def test_rooms_view_search_is_case_insensitive(self):
        """Test that search is case insensitive"""
        response = self.client.get(self.url, {'search': 'room 1'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['rooms']), 2)
        self.assertContains(response, 'Room 1.1')
        self.assertContains(response, 'Room 1.2')
    
    def test_rooms_view_search_with_whitespace(self):
        """Test that search handles whitespace correctly"""
        response = self.client.get(self.url, {'search': '  Room 2  '})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['rooms']), 2)
        self.assertContains(response, 'Room 2.1')
        self.assertContains(response, 'Room 2.2')
    
    def test_rooms_view_empty_search_shows_all_rooms(self):
        """Test that empty search parameter shows all rooms"""
        response = self.client.get(self.url, {'search': ''})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['rooms']), 5)
    
    def test_rooms_view_contains_search_form(self):
        """Test that the view includes the search form"""
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertIn('form', response.context)
        self.assertIsInstance(response.context['form'], RoomFilterForm)
    
    def test_rooms_view_preserves_search_query_in_context(self):
        """Test that search query is preserved in context"""
        response = self.client.get(self.url, {'search': 'Room 1'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['search_query'], 'Room 1')
