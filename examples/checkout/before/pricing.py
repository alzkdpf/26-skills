from shipping import fee


def quote(cart):
    subtotal = sum(cart)
    return subtotal + fee(subtotal)
