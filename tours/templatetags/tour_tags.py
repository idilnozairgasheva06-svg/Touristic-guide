from django import template

register = template.Library()


# In a template: {% load tour_tags %} and then {{ review.rating|stars }}
@register.filter
def stars(rating):
    """4 -> ★★★★☆"""
    full = round(rating or 0)
    return '★' * full + '☆' * (5 - full)
