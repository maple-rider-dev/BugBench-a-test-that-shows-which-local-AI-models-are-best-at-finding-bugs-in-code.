class Cart:
    """A shopping cart that belongs to one customer."""

    items = []

    def __init__(self, customer):
        self.customer = customer

    def add(self, name, price, quantity=1):
        self.items.append((name, price, quantity))

    def total(self):
        return sum(price * quantity for _, price, quantity in self.items)

    def summary(self):
        return f"{self.customer}: {len(self.items)} lines, {self.total()}"
