from django.shortcuts import render
from django.views import View
from django.db.models import F, Count
from ..models import Room
from ..forms import RoomSearchForm
from ..form_dates import Ymd


class RoomSearchView(View):
    def get(self, request):
        room_search_form = RoomSearchForm()
        context = {'form': room_search_form}
        return render(request, "booking_search_form.html", context)

    def post(self, request):
        query = request.POST.dict()
        checkin = Ymd.Ymd(query['checkin'])
        checkout = Ymd.Ymd(query['checkout'])
        total_days = checkout - checkin

        filters = {'room_type__max_guests__gte': query['guests']}
        exclude = {
            'booking__checkin__lte': query['checkout'],
            'booking__checkout__gte': query['checkin'],
            'booking__state__exact': "NEW"
        }

        rooms = (Room.objects
            .filter(**filters)
            .exclude(**exclude)
            .annotate(total=total_days*F('room_type__price'))
            .order_by("room_type__max_guests", "name")
        )

        total_rooms = (Room.objects
            .filter(**filters)
            .values("room_type__name", "room_type")
            .exclude(**exclude)
            .annotate(total=Count('room_type'))
            .order_by("room_type__max_guests"))

        data = {'total_days': total_days}
        url_query = request.POST.urlencode()
        context = {
            "rooms": rooms,
            "total_rooms": total_rooms,
            "query": query,
            "url_query": url_query,
            "data": data
        }
        return render(request, "search.html", context)


class RoomsView(View):
    def get(self, request):
        rooms = Room.objects.all().values("name", "room_type__name", "id")
        context = {'rooms': rooms}
        return render(request, "rooms.html", context)


class RoomDetailsView(View):
    def get(self, request, pk):
        room = Room.objects.get(id=pk)
        bookings = room.booking_set.all()
        context = {'room': room, 'bookings': bookings}
        return render(request, "room_detail.html", context)
