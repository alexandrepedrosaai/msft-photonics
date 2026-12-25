# src/photonic_mermaid_mesh/optics.py
"""
optics.py
---------
Module for modeling photonic mesh optical components and generating Mermaid diagrams.

This can be integrated into a photonic_mermaid_mesh project to visualize optical paths.
"""

import math
from typing import List, Dict, Optional


class OpticalComponent:
    """Base class for optical components."""
    def __init__(self, name: str):
        if not name or not isinstance(name, str):
            raise ValueError("Component name must be a non-empty string.")
        self.name = name

    def __repr__(self):
        return f"{self.__class__.__name__}({self.name})"


class BeamSplitter(OpticalComponent):
    """Represents a beam splitter with a given splitting ratio."""
    def __init__(self, name: str, ratio: float = 0.5):
        super().__init__(name)
        if not (0 < ratio < 1):
            raise ValueError("Splitting ratio must be between 0 and 1.")
        self.ratio = ratio


class PhaseShifter(OpticalComponent):
    """Represents a phase shifter with a given phase in radians."""
    def __init__(self, name: str, phase: float = 0.0):
        super().__init__(name)
        self.phase = phase % (2 * math.pi)  # Normalize phase


class OpticalMesh:
    """Represents a mesh of optical components."""
    def __init__(self):
        self.components: List[OpticalComponent] = []
        self.connections: List[tuple] = []

    def add_component(self, component: OpticalComponent):
        if not isinstance(component, OpticalComponent):
            raise TypeError("component must be an instance of OpticalComponent.")
        self.components.append(component)

    def connect(self, src: str, dst: str):
        if src == dst:
            raise ValueError("Cannot connect a component to itself.")
        self.connections.append((src, dst))

    def to_mermaid(self) -> str:
        """Generate a Mermaid diagram representation."""
        lines = ["graph LR"]
        for src, dst in self.connections:
            lines.append(f"    {src} --> {dst}")
        return "\n".join(lines)


# Example usage
if __name__ == "__main__":
    mesh = OpticalMesh()
    mesh.add_component(BeamSplitter("BS1", ratio=0.5))
    mesh.add_component(PhaseShifter("PS1", phase=math.pi / 4))
    mesh.connect("BS1", "PS1")
    mesh.connect("PS1", "BS1")  # Example loop

    print("Mermaid Diagram:")
    print(mesh.to_mermaid())
