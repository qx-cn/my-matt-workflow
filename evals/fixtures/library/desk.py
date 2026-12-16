"""Library desk operations."""


def reminder(due, now, returned):
    return not returned and now >= due


def renew(kind, overdue):
    if kind in {"book", "atlas", "score"} and overdue:
        return "declined"
    return "renewed"


def available(name, lookup):
    if not name:
        return False
    return lookup(name)


def confirm(confirmed, section):
    return confirmed | {section}


def publish(required, confirmed):
    return "published" if required <= confirmed else "draft"
