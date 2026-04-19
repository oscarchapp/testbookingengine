from django.test import TestCase
from pms.forms import RoomSearchForm
from pms.models import Room, Room_type


# Tests para verificar la búsqueda de habitaciones
class RoomsViewSearchLogicTest(TestCase):
    """Tests para verificar la lógica de búsqueda de habitaciones"""
    def setUp(self):
        """Crear datos de prueba"""
        # Crear tipos de habitación
        self.room_type_1 = Room_type.objects.create(name='Estándar', price=100, max_guests=2)
        self.room_type_2 = Room_type.objects.create(name='Suite', price=200, max_guests=4)
        
        # Crear habitaciones
        self.room_1 = Room.objects.create(name='Room 1.1', room_type=self.room_type_1, description='Habitación estándar 1')
        self.room_2 = Room.objects.create(name='Room 1.2', room_type=self.room_type_1, description='Habitación estándar 2')
        self.room_3 = Room.objects.create(name='Room 2.1', room_type=self.room_type_2, description='Suite 1')

    def test_rooms_filter_shows_all_rooms(self):
        """Verificar que sin filtro se muestran todas las habitaciones"""
        rooms = Room.objects.all().values("name", "room_type__name", "id")
        self.assertEqual(rooms.count(), 3)

    def test_rooms_filter_search_by_name_partial_match(self):
        """Verificar que la búsqueda funciona con coincidencia parcial"""
        rooms = Room.objects.filter(name__icontains='Room 1').values("name", "room_type__name", "id")
        self.assertEqual(rooms.count(), 2)
        room_names = [room['name'] for room in rooms]
        self.assertIn('Room 1.1', room_names)
        self.assertIn('Room 1.2', room_names)
        self.assertNotIn('Room 2.1', room_names)

    def test_rooms_filter_search_by_exact_name(self):
        """Verificar que se puede buscar por nombre exacto"""
        rooms = Room.objects.filter(name__icontains='Room 2.1').values("name", "room_type__name", "id")
        self.assertEqual(rooms.count(), 1)
        self.assertEqual(list(rooms)[0]['name'], 'Room 2.1')

    def test_rooms_filter_search_no_results(self):
        """Verificar que búsqueda sin resultados devuelve lista vacía"""
        rooms = Room.objects.filter(name__icontains='Inexistente').values("name", "room_type__name", "id")
        self.assertEqual(rooms.count(), 0)

    def test_rooms_filter_search_case_insensitive(self):
        """Verificar que la búsqueda es case-insensitive"""
        rooms = Room.objects.filter(name__icontains='room 1').values("name", "room_type__name", "id")
        self.assertEqual(rooms.count(), 2)

    def test_rooms_filter_search_empty_string(self):
        """Verificar que un string vacío muestra todas las habitaciones"""
        rooms = Room.objects.filter(name__icontains='').values("name", "room_type__name", "id")
        self.assertEqual(rooms.count(), 3)


class RoomSearchFormTest(TestCase):
    """Tests para verificar que el formulario RoomSearchForm se renderiza correctamente"""
    def test_room_search_form_has_name_field(self):
        """Verificar que el formulario contiene el campo 'name'"""
        form = RoomSearchForm()
        self.assertIn('name', form.fields)
        self.assertEqual(form.fields['name'].label, 'Buscar habitación')
        
    def test_room_search_form_renders_name_field(self):
        """Verificar que el campo 'name' se renderiza correctamente en HTML"""
        form = RoomSearchForm()
        html = str(form['name'])
        self.assertIn('type=', html)
        self.assertIn('name="name"', html)

    def test_room_search_form_is_valid(self):
        """Verificar que el formulario se puede crear correctamente"""
        form = RoomSearchForm()
        self.assertIsNotNone(form)
        # Verificar que tiene los campos esperados
        self.assertIn('name', form.fields)
