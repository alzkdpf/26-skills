def page(items, offset, limit):
    rows = items[offset:offset + limit + 1]
    has_more = len(rows) > limit
    return rows[:limit], has_more
