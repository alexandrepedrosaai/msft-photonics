class MajoranaOperator:
    def __init__(self, index):
        self.index = index

    def braid(self, other):
        return f"Braid({self.index},{other.index})"
