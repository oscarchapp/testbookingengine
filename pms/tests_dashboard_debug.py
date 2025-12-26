from django.test import TestCase, Client
import io
from contextlib import redirect_stdout


class DashboardDebugPrintsTest(TestCase):
    def setUp(self):
        self.client = Client()

    def test_dashboard_debug_prints_include_occupancy_and_totals(self):
        """GET /dashboard-debug/ should return 200 and print debug info with occupancy and totals."""
        f = io.StringIO()
        with redirect_stdout(f):
            resp = self.client.get('/dashboard-debug/')

        # response must be successful
        self.assertEqual(resp.status_code, 200)

        out = f.getvalue()
        # Basic sanity checks on the printed debug output
        self.assertIn('📊 DASHBOARD DEBUG', out)
        self.assertIn('DATOS PARA % OCUPACIÓN', out)
        self.assertIn('Reservas confirmadas totales', out)
        self.assertIn('Total habitaciones', out)

        # Also assert the debug output is embedded in the HTML response
        self.assertContains(resp, 'Salida de print()')
        self.assertContains(resp, 'Reservas confirmadas totales')
        self.assertContains(resp, 'Total habitaciones')
