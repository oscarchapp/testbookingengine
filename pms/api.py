from django.views import View

from .models import Room
from django.shortcuts import render

class RoomsByNameView(View):
    def get(self, request):
        
        name = request.GET.get("name", "")

        # renders a list of rooms whose name contains the provided value
        rooms = Room.objects.all().values("name", "room_type__name", "id") if "" == name else Room.objects.filter(name__icontains=name).values("name", "room_type__name", "id")
        context = {
            'rooms': rooms
        }
        return render(request, "room_list.html", {"rooms": rooms})
        