def page(items, offset, limit):
    rows = items[offset:offset + limit]
    has_more = offset + len(rows) < len(items)
    return rows, has_more
