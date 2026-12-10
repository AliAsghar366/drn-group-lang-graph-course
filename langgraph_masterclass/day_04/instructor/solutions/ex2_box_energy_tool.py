"""Solution — Exercise 2: a particle-in-a-box tool and a reviewer rule that checks the physics."""
from langchain_core.tools import tool
from common import decay

@tool
def box_energy_ev(n: int, width_nm: float) -> float:
    """Energy in electronvolts of level n (n >= 1) for an electron in a 1D infinite square well of width width_nm nanometres."""
    return decay.particle_in_box_energy_ev(n, width_nm * 1e-9)

def review_levels(e1: float, e2: float) -> str:
    """'' when E2/E1 is 4, as theory requires; otherwise what to fix."""
    return "" if abs(e2 / e1 - 4) < 1e-6 else "E2/E1 must equal 4 for an infinite well; check n and the width"
