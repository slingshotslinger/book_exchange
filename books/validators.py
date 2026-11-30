import re
from django.core.exceptions import ValidationError


def validate_isbn(value):
    """Validate ISBN-10 or ISBN-13 format and check digit."""
    cleaned = re.sub(r'[-\s]', '', (value or '').strip().upper())

    if len(cleaned) == 10:
        if not re.match(r'^\d{9}[\dX]$', cleaned):
            raise ValidationError('ISBN-10 must contain 9 digits followed by a digit or X.')
        total = sum(
            (10 if ch == 'X' else int(ch)) * (10 - idx)
            for idx, ch in enumerate(cleaned)
        )
        if total % 11 != 0:
            raise ValidationError('Invalid ISBN-10 check digit.')
    elif len(cleaned) == 13:
        if not re.match(r'^(978|979)\d{10}$', cleaned):
            raise ValidationError('ISBN-13 must be 13 digits starting with 978 or 979.')
        total = sum(
            int(ch) * (1 if idx % 2 == 0 else 3)
            for idx, ch in enumerate(cleaned)
        )
        if total % 10 != 0:
            raise ValidationError('Invalid ISBN-13 check digit.')
    else:
        raise ValidationError('ISBN must be a valid 10-digit or 13-digit ISBN (hyphens allowed).')
