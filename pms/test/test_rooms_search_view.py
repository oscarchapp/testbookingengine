from django.test import TestCase
from django.urls import reverse
from django.db.models import Q
from pms.models import Room, Room_type  

class RoomsSearchViewTests(TestCase):

    def setUp(self):
        self.room_type = Room_type.objects.create(name="Suite", max_guests=2, price=100)
        self.room1 = Room.objects.create(name="101", room_type=self.room_type)
        self.room2 = Room.objects.create(name="202", room_type=self.room_type)

    def test_redirect_if_no_query(self):
        """
        Should redirect to 'rooms' view if no q parameter is passed.
        """
        url = reverse('rooms_search')
        response = self.client.get(url)

        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('rooms'))

    def test_filter_rooms_by_query(self):
        """
        Should return only the rooms that match the search.
        """
        url = reverse('rooms_search')
        response = self.client.get(url, {'q': '101'})

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'rooms.html')

        rooms = response.context['rooms']
        self.assertTrue(any(r['name'] == '101' for r in rooms))
        self.assertFalse(any(r['name'] == '202' for r in rooms))
        self.assertEqual(response.context['q'], '101')
        self.assertTrue(response.context['filter'])

    def test_filter_rooms_no_results(self):
        """
        Should return an empty list if there are no matches.
        """
        url = reverse('rooms_search')
        response = self.client.get(url, {'q': 'zzz'})

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'rooms.html')

        rooms = list(response.context['rooms'])
        self.assertEqual(len(rooms), 0)