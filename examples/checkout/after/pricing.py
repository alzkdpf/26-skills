from discounts import discounted
from shipping import fee


def quote(cart):
    subtotal = sum(cart)
    net = discounted(subtotal)
    shipping = fee(net)
    return {"total": net + shipping, "shipping": shipping}
