from typing import Dict, Any

class ConfidenceEngine:
    """
    Assign deterministic confidence.
    Recruiter CSV: 0.95
    GitHub: 0.80
    Calculated field: 0.70
    Overall confidence: Average of populated fields.
    """
    SOURCE_CONFIDENCE = {
        "Recruiter CSV": 0.95,
        "Resume": 0.90,
        "GitHub": 0.80,
        "Unknown": 0.70,
        "Merged": 0.85
    }

    def calculate(self, resolved_data: Dict[str, Any]) -> Dict[str, Any]:
        chosen_sources = resolved_data.get("_chosen_sources", {})
        
        populated_count = 0
        total_confidence = 0.0
        
        scalars = ["full_name", "location", "headline", "years_experience"]
        for s in scalars:
            if resolved_data.get(s):
                populated_count += 1
                source = chosen_sources.get(s, "Unknown")
                total_confidence += self.SOURCE_CONFIDENCE.get(source, 0.70)
                
        arrays = ["emails", "phones", "skills", "links"]
        for a in arrays:
            if resolved_data.get(a):
                populated_count += 1
                total_confidence += self.SOURCE_CONFIDENCE.get("Merged", 0.85)
        
        if populated_count > 0:
            resolved_data["overall_confidence"] = round(total_confidence / populated_count, 2)
        else:
            resolved_data["overall_confidence"] = 0.0
            
        return resolved_data
