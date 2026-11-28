def positive_number(value, *, allow_zero=False):
    try: n = float(value)
    except (TypeError, ValueError): raise ValueError('Enter a valid number.')
    if n < 0 or (n == 0 and not allow_zero): raise ValueError('Value must be positive.')
    return n

def positive_int(value, *, allow_zero=False):
    try: n = int(value)
    except (TypeError, ValueError): raise ValueError('Enter a whole number.')
    if n < 0 or (n == 0 and not allow_zero): raise ValueError('Value must be positive.')
    return n

def validate_days_nights(days, nights):
    days, nights = positive_int(days), positive_int(nights, allow_zero=True)
    if nights > days: raise ValueError('Nights cannot exceed days.')
    return days, nights


def non_empty(value, field='Value'):
    value = str(value).strip()
    if not value: raise ValueError(f'{field} cannot be empty.')
    return value
