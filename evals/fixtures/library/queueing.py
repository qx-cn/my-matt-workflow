def retry(printer, ticket):
    try:
        printer.submit(ticket)
    except ConnectionError:
        return "pending"
    return "accepted"


def status(printer, ticket):
    return "ready" if printer.read(ticket) is not None else "accepted"
