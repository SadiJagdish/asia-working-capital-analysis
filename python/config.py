from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
AS_OF_DATE = "2026-08-01"
TTM_START = "2025-08-01"
COGS_RATE = 0.72
OPERATING_MARKETS = ["Hong Kong", "Singapore", "Malaysia", "Thailand", "India"]
