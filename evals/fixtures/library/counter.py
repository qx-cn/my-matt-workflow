from queueing import retry, status


def collect(printer, ticket):
    if retry(printer, ticket) == "pending":
        return "pending"
    if status(printer, ticket) == "ready":
        return ("delivered", printer.read(ticket))
    return "waiting"


def label(title):
    return title.strip().upper()
