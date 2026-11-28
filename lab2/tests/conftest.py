import sys
from pathlib import Path

lab2_dir = Path(__file__).resolve().parents[1]
parent_dir = lab2_dir.parent
if str(parent_dir) not in sys.path:
    sys.path.insert(0, str(parent_dir))