from django.shortcuts import render
from django.views import View
from ..services.dashboard_service import get_dashboard_data

class DashboardView(View):
    def get(self, request):
        context = {'dashboard': get_dashboard_data()}
        return render(request, "dashboard.html", context)
