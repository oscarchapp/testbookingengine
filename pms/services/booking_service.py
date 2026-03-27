from ..models import Booking


def is_room_available(room, checkin, checkout, exclude_booking_id=None):
    """
    Valida si una habitación está disponible en las fechas especificadas.
    bool: True si disponible, False si hay conflicto
    """
    conflicts = Booking.objects.filter(
        state=Booking.NEW,
        room=room,
        checkin__lte=checkout,
        checkout__gte=checkin,
    )

    if exclude_booking_id:
        conflicts = conflicts.exclude(id=exclude_booking_id)

    return not conflicts.exists()
