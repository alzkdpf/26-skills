from pricing import quote


def checkout(cart):
    return {"total": quote(cart)}
