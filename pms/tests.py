from django.test import TestCase,override_settings
from .models import Room, Room_type

@override_settings(STATICFILES_STORAGE='django.contrib.staticfiles.storage.StaticFilesStorage')
class RoomSearchTestCase(TestCase):
    def setUp(self):
        
        self.room_type = Room_type.objects.create(name="Simple", price=20, max_guests=1)
        
        Room.objects.create(name="Room 1.1", room_type=self.room_type,description="lorem ipsuum")
        Room.objects.create(name="Room 1.2", room_type=self.room_type,description="lorem ipsuum")
        Room.objects.create(name="Room 2.1", room_type=self.room_type,description="lorem ipsuum")
        Room.objects.create(name="Room 4.1", room_type=self.room_type,description="lorem ipsuum")


    def test_search_no_query_returns_all(self):
        """ 
        case: no query param introduced
        expect: return all rooms available in this case 4 rooms 
        """
        response = self.client.get('/rooms/') 
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['rooms']), 4)

    def test_search_prefix_match(self):
        """
        case: user introduce Room 1
        expect: Room 1.1 & Room 1.2 
        """
        response = self.client.get('/rooms/?q=Room 1')
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['rooms']), 2)

    def test_search_no_match(self):
        """
        case: user introduce invalid room name
        expect: 0 rooms
        """
         
        response = self.client.get('/rooms/?q=Example')
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['rooms']), 0)
