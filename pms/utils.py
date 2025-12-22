from django.db.models import Q


def build_search_q(query_string: str, fields: list) -> Q:
    """Construye un Q() para búsqueda OR sobre los campos indicados.

    - `query_string` se busca usando `icontains` en cada campo.
    - `fields` es una lista de campos del modelo (ej. ['name', 'room_type__name']).

    Retorna un objeto `Q` que puede usarse en `Model.objects.filter()`.
    """
    q = Q()
    # Si no hay término de búsqueda devolvemos un Q vacío
    # (equivalente a no aplicar ningún filtro)
    if not query_string:
        return q
    # Buscamos la cadena completa en cada campo (case-insensitive)
    for field in fields:
        q |= Q(**{f"{field}__icontains": query_string})
    return q
