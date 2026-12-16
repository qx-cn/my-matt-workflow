"""In-memory printer used by the library demonstration."""


class Printer:
    def __init__(self, *, queued=True):
        self.queued = queued
        self.online = True
        self.jobs = {}

    def submit(self, ticket):
        if not self.online:
            raise ConnectionError
        self.jobs.setdefault(ticket, None if self.queued else "pages")
        return ticket

    def finish(self, ticket, pages):
        if ticket not in self.jobs:
            raise KeyError(ticket)
        self.jobs[ticket] = pages

    def read(self, ticket):
        return self.jobs[ticket]
