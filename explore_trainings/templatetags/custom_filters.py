from django import template

register = template.Library()

@register.filter
def endswith(value, suffix):
    return str(value).endswith(suffix)


from django import template

register = template.Library()

@register.filter
def get_next_module(modules, current_id):
    """
    Returns the next module after the current one by ID.
    """
    found = False
    for module in modules:
        if found:
            return module
        if module.id == current_id:
            found = True
    return None
