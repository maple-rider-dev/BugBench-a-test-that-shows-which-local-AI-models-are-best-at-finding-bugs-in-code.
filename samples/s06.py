class Inventory:
    """Track stock counts by product code."""

    def __init__(self):
        self._stock = {}

    def add(self, code, quantity):
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        self._stock[code] = self._stock.get(code, 0) + quantity

    def take(self, code, quantity):
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        available = self._stock.get(code, 0)
        if quantity > available:
            raise LookupError("not enough stock")
        self._stock[code] = available - quantity

    def purge_empty(self):
        """Delete codes with no stock and return them sorted."""
        empty = [code for code, count in self._stock.items() if count == 0]
        for code in empty:
            del self._stock[code]
        return sorted(empty)

    def codes(self):
        return sorted(self._stock)
