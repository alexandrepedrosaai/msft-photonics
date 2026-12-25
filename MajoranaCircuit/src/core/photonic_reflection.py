class PhotonicBandgapMirror:
    def __init__(self, n1, n2, periods):
        self.n1 = n1
        self.n2 = n2
        self.periods = periods

    def reflectivity(self):
        r = abs((self.n1 - self.n2) / (self.n1 + self.n2))
        return pow(r, 2 * self.periods)
