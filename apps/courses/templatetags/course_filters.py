from django import template

register = template.Library()

@register.filter
def lookup(dictionary, key):
    return dictionary.get(str(key)) if dictionary is not None else {}

@register.filter
def format_duration(seconds):
    if not seconds or seconds is None:
        return "00:00"
    minutes = int(seconds // 60)
    secs = int(seconds % 60)
    return f"{minutes:02d}:{secs:02d}"