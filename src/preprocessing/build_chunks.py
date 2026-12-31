import re
import json
from pathlib import Path
from typing import List, Dict

RAW_JSON = Path("data/raw/truyen_kieu_raw.json")
PROCESSED_DIR = Path("data/processed")
OUTPUT_JSON = PROCESSED_DIR / "truyen_kieu_chunks.json"

STAGES = []

def assign_stage():
    # Assign narrative stages based on line numbers or content patterns
    return

def detect_characters():
    # Detect characters appearing in the chunks based on names or pronouns
    return

def build_chunks():
    # Group verse lines into even-sized chunks to preserve lục - bát (six - eight) couplets.
    return

def main():
    return

if __name__ == "__main__":
    main()