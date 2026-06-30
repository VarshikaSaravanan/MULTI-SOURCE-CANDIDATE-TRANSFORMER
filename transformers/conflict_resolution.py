from typing import Dict, Any

class ConflictResolutionEngine:
    """
    When two sources disagree, apply deterministic priority.
    Priority: Recruiter CSV > Resume > GitHub
    If still unresolved: Use first valid value.
    Never choose randomly. Document the reason.
    """
    PRIORITY = ["Recruiter CSV", "Resume", "GitHub"]

    def resolve(self, merged_data: Dict[str, Any]) -> Dict[str, Any]:
        scalars = ["full_name", "location", "headline", "years_experience"]
        resolved = dict(merged_data)
        
        resolved["_chosen_sources"] = {}
        
        for s in scalars:
            potentials = merged_data.get(s, [])
            if not potentials:
                resolved[s] = None
                continue
                
            def get_priority(source_name: str) -> int:
                try:
                    return self.PRIORITY.index(source_name)
                except ValueError:
                    return 999
                    
            potentials.sort(key=lambda x: get_priority(x[1]))
            chosen_val, chosen_source = potentials[0]
            
            resolved[s] = chosen_val
            resolved["_chosen_sources"][s] = chosen_source
            
        return resolved
