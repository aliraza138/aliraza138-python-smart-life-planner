import math

def required_rooms(travellers, room_capacity):
    if travellers <= 0 or room_capacity <= 0: raise ValueError('Travellers and room capacity must be positive.')
    return math.ceil(travellers / room_capacity)

def pkr(value):
    return f"PKR {value:,.2f}"
