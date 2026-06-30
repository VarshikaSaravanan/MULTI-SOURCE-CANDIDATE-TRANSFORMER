import csv
from typing import List, Dict, Any

class CSVParser:
    """
    Parses a CSV file containing candidate data.
    Only reads CSV and returns extracted raw values.
    No normalization, no merge, no confidence, no validation.
    """
    def parse(self, filepath: str) -> List[Dict[str, Any]]:
        results = []
        try:
            with open(filepath, mode='r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    results.append(dict(row))
        except Exception as e:
            # Error handling: Continue gracefully if missing CSV
            print(f"CSVParser warning: Could not read {filepath}: {e}")
            
        return results
