
from decimal import Decimal, InvalidOperation
from django import template

register = template.Library()


@register.filter
def indian_number(value):
    if value is None or value == "":
        return "0"

    try:
        number = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        return value

    sign = "-" if number < 0 else ""
    exponent = number.as_tuple().exponent
    decimal_places = max(-exponent, 0) if isinstance(exponent, int) else 0

    formatted = f"{abs(number):.{decimal_places}f}"
    integer_part, separator, decimal_part = formatted.partition(".")

    if len(integer_part) > 3:
        last_three = integer_part[-3:]
        remaining = integer_part[:-3]

        groups = []

        while remaining:
            groups.insert(0, remaining[-2:])
            remaining = remaining[:-2]

        integer_part = ",".join(groups + [last_three])

    result = sign + integer_part

    if separator:
        result += "." + decimal_part

    return result
