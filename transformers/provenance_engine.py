from typing import Dict, Any

class ProvenanceEngine:
    """
    Every final field should remember which source produced it and how it was extracted.
    """
    def generate_provenance(self, resolved_data: Dict[str, Any]) -> Dict[str, Any]:
        provenance = {}
        chosen_sources = resolved_data.get("_chosen_sources", {})
        
        scalars = ["full_name", "location", "headline", "years_experience"]
        for s in scalars:
            if resolved_data.get(s):
                provenance[s] = {
                    "source": chosen_sources.get(s, "Unknown"),
                    "method": "conflict_resolution_priority"
                }
                
        arrays = ["emails", "phones", "skills", "links", "experience", "education"]
        for a in arrays:
            if resolved_data.get(a):
                provenance[a] = {
                    "source": "Multiple",
                    "method": "set_union_merge"
                }
            
        provenance_list = []
        for k, v in provenance.items():
            provenance_list.append({
                "field": k,
                "source": v["source"],
                "method": v["method"]
            })
            
        resolved_data["provenance"] = provenance_list
        
        if "_chosen_sources" in resolved_data:
            del resolved_data["_chosen_sources"]
            
        return resolved_data
