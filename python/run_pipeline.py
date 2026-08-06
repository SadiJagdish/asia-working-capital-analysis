"""Run the project from raw data generation through final analytical outputs."""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = ["00_generate_synthetic_data.py", "01_data_cleaning.py", "02_working_capital_analysis.py", "03_scenario_analysis.py"]

for script in SCRIPTS:
    print(f"\n>>> {script}")
    subprocess.run([sys.executable, str(HERE / script)], check=True, cwd=HERE)
