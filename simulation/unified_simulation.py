class UnifiedSimulation:
    def __init__(self, fiber, ai_matrix, majorana):
        self.fiber = fiber
        self.ai_matrix = ai_matrix
        self.majorana = majorana

    def run(self):
        phase = self.fiber.phase()
        reflect = self.fiber.attenuation()
        return {
            "phase": phase,
            "attenuation": reflect,
            "majorana": self.majorana.braid(self.majorana)
        }
