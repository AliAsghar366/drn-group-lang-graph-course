"""Exercise 2 (quantum stretch) — give the analyst a new tool.

Write a tool `box_energy_ev(n, width_nm)` that returns the energy in eV of level n for an electron in a 1D
infinite square well of the given width (use common.decay.particle_in_box_energy_ev; mind the units: nm -> m).
  * the docstring becomes the description the model reads: say what it computes, in which units
  * type hints become the JSON schema: n is an int, width_nm is a float
  * then add it to TOOLS in labs/08_analyst_reviewer.py and write one reviewer rule:
    E2 / E1 must be 4 (to 1e-6) or the reviewer hands the answer back
Done when: the tool's schema has exactly the properties n and width_nm, and box_energy_ev(1, 1.0) is about 0.376.
"""
from langchain_core.tools import tool
from common import decay

# TODO: decorate with @tool, add a clear docstring and type hints
def box_energy_ev(n, width_nm):
    raise NotImplementedError
