import pathlib
import sys

# `examples/` enthalten die isolierten Schnittstellen-Repräsentationen.
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "examples"))