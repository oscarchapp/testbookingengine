from django.test import TestCase, Client
from django.urls import reverse

# Testeo de URLs
class URLsTest(TestCase):
    
    def setUp(self):
        self.client = Client()

    def test_home_url_responds(self):
        response = self.client.get('/')
        self.assertIn(response.status_code, [200, 302])

    def test_dashboard_url_responds(self):
        response = self.client.get('/dashboard/')
        self.assertIn(response.status_code, [200, 302])


class HomeViewTest(TestCase):
    
    def setUp(self):
        self.client = Client()
        
    def test_home_view_accessible(self):
        response = self.client.get('/')
        self.assertIn(response.status_code, [200, 302])

    def test_home_url_name_works(self):
        url = reverse('home')
        self.assertEqual(url, '/')


class DashboardViewTest(TestCase):
    
    def setUp(self):
        self.client = Client()
        
    def test_dashboard_accessible(self):
        response = self.client.get('/dashboard/')
        self.assertIn(response.status_code, [200, 302])

    def test_dashboard_url_name_works(self):
        url = reverse('dashboard')
        self.assertEqual(url, '/dashboard/')


class URLNamesTest(TestCase):
    
    def test_all_basic_url_names_resolve(self):
        url_names = [
            'home',
            'search', 
            'booking_search',
            'dashboard'
        ]
        
        for name in url_names:
            with self.subTest(url_name=name):
                try:
                    url = reverse(name)
                    self.assertIsNotNone(url)
                except Exception as e:
                    self.fail(f"URL name '{name}' failed to resolve: {e}")

    def test_parameterized_url_names_resolve(self):
        parameterized_urls = [
            ('booking', {'pk': '1'}),
            ('edit_booking', {'pk': '1'}),
            ('delete_booking', {'pk': '1'})
        ]
        
        for name, kwargs in parameterized_urls:
            with self.subTest(url_name=name):
                try:
                    url = reverse(name, kwargs=kwargs)
                    self.assertIsNotNone(url)
                except Exception as e:
                    self.fail(f"URL name '{name}' failed to resolve: {e}")


class ViewsBasicTest(TestCase):
    
    def setUp(self):
        self.client = Client()

    def test_views_dont_crash(self):
        urls_to_test = [
            '/',
            '/dashboard/'
        ]
        
        for url in urls_to_test:
            with self.subTest(url=url):
                try:
                    response = self.client.get(url)
                    self.assertIsNotNone(response.status_code)
                    self.assertLess(response.status_code, 500)  
                except Exception as e:
                    self.fail(f"URL '{url}' caused an exception: {e}")
