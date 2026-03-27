from datetime import date, datetime, time
from django.db.models import Sum
from django.utils.timezone import make_aware
from ..models import Booking, Room
 

def get_dashboard_data():
    today = date.today()

    today_min = make_aware(datetime.combine(today, time.min))
    today_max = make_aware(datetime.combine(today, time.max))
    today_range = (today_min, today_max)

    # bookings created today
    new_bookings = Booking.objects.filter(
        created__range=today_range
    ).count()

    # checkin guests
    incoming = Booking.objects.filter(
        checkin=today
    ).exclude(state="DEL").count()

    # checkout guests
    outcoming = Booking.objects.filter(
        checkout=today
    ).exclude(state="DEL").count()

    # invoiced today
    invoiced = Booking.objects.filter(
        created__range=today_range
    ).exclude(state="DEL").aggregate(total=Sum('total'))["total"] or 0

    # total rooms
    total_rooms = Room.objects.count()

    confirmed_bookings = Booking.objects.filter(
        state=Booking.NEW,       # excluye canceladas aunque las fechas coincidan
        checkin__lte=today,
        checkout__gt=today,
    ).count()

    occupancy_rate = (
        (confirmed_bookings / total_rooms) * 100
        if total_rooms > 0 else 0
    )

    return {
        'new_bookings': new_bookings,
        'incoming_guests': incoming,
        'outcoming_guests': outcoming,
        'invoiced': invoiced,
        'occupancy_rate': occupancy_rate
    }