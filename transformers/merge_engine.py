from typing import Dict, Any, List

class MergeEngine:
    """
    Combine candidate data from multiple sources.
    Merge duplicate emails, phones, skills, links.
    """
    def merge(self, records: List[Dict[str, Any]]) -> Dict[str, Any]:
        if not records:
            return {}
            
        merged: Dict[str, Any] = {
            "emails": set(),
            "phones": set(),
            "links": set(),
            "skills": set(),
            "experience": [],
            "education": []
        }
        
        # We group scalars to let ConflictResolutionEngine decide deterministically.
        scalars = ["full_name", "location", "headline", "years_experience"]
        for s in scalars:
            merged[s] = []
            
        for r in records:
            if r.get("emails"):
                merged["emails"].update(r["emails"])
            if r.get("phones"):
                merged["phones"].update(r["phones"])
            if r.get("links"):
                merged["links"].update(r["links"])
            if r.get("skills"):
                merged["skills"].update(r["skills"])
                
            if r.get("experience"):
                merged["experience"].extend(r["experience"])
                
            for s in scalars:
                val = r.get(s)
                if val is not None and val != "":
                    merged[s].append((val, r.get("_source_name", "Unknown")))
                    
        merged["emails"] = list(merged["emails"])
        merged["phones"] = list(merged["phones"])
        merged["links"] = list(merged["links"])
        merged["skills"] = list(merged["skills"])
        
        return merged
