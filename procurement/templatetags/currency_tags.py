
from django import template
from decimal import Decimal, InvalidOperation

register = template.Library()


@register.filter
def indian_number(value):
    try:
        number = Decimal(str(value))
        formatted = f"{abs(number):.2f}"

        integer_part, decimal_part = formatted.split(".")

        if len(integer_part) > 3:
            last_three = integer_part[-3:]
            remaining = integer_part[:-3]

            groups = []

            while remaining:
                groups.insert(0, remaining[-2:])
                remaining = remaining[:-2]

            integer_part = ",".join(groups + [last_three])

        result = f"{integer_part}.{decimal_part}"

        if number < 0:
            result = "-" + result

        return result

    except (InvalidOperation, ValueError, TypeError):
        return value
