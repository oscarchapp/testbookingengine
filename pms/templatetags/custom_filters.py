from django import template

register = template.Library()

@register.filter(name='type')
def type_filter(value):
    """Return the type name of the value for debugging templates."""
    try:
        return type(value).__name__
    except Exception:
        return 'unknown'
