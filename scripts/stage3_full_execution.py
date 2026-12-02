"""Run only the explicitly authorized, fixed Stage 3 full-stage namespace."""
from pathlib import Path
import sys
if str(Path.cwd()) not in sys.path:sys.path.insert(0,str(Path.cwd()))
from src.v2.forecasting.controller import run
if __name__=='__main__':
 run(Path('data/v2/stage3/full_stage_20261102_v1'))
