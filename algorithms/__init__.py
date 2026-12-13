"""My exact solver, with explicitly attributed external comparison methods.

Run tools/prepare_upstream.py before using the shared simulator or baselines.
Their files remain outside the tracked individual portfolio.
"""
from pathlib import Path
import sys

_upstream = Path(__file__).resolve().parents[1] / ".external" / "upstream"
if (_upstream / "simulator.py").is_file():
    sys.path.append(str(_upstream))
    __path__.append(str(_upstream / "algorithms"))
