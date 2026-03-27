from django.shortcuts import render, redirect
from django.views import View
from django.db.models import Q
from ..models import Booking
from ..forms import RoomSearchForm


class BookingSearchView(View):
    def get(self, request):
        query = request.GET.dict()
        if "filter" not in query:
            return redirect("/")
        bookings = (Booking.objects
            .filter(Q(code__icontains=query['filter']) | Q(customer__name__icontains=query['filter']))
            .order_by("-created"))
        room_search_form = RoomSearchForm()
        context = {
            'bookings': bookings,
            'form': room_search_form,
            'filter': True
        }
        return render(request, "home.html", context)
