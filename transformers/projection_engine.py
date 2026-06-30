from typing import Dict, Any

class ProjectionEngine:
    """
    The internal canonical model must NEVER change.
    Instead create a runtime configuration output.
    Renames fields, removes fields, includes confidence/provenance.
    Supports missing value behaviour: null, omit, error
    """
    def __init__(self, config: Dict[str, Any]):
        self.config = config

    def project(self, final_data: Dict[str, Any]) -> Dict[str, Any]:
        projected = {}
        fields_config = self.config.get("Fields", [])
        global_missing = self.config.get("on_missing", "omit")
        
        for field in fields_config:
            out_field = field.get("path")
            in_field = field.get("from", out_field)
            is_required = field.get("required", False)
            norm_type = field.get("normalize")
            
            # Handle array syntax like emails[0]
            val = None
            if "[" in in_field and in_field.endswith("]"):
                base_field = in_field.split("[")[0]
                idx_str = in_field.split("[")[1].replace("]", "")
                base_val = final_data.get(base_field)
                if isinstance(base_val, list) and len(base_val) > 0:
                    try:
                        idx = int(idx_str) if idx_str else 0
                        val = base_val[idx] if len(base_val) > idx else None
                    except ValueError:
                        val = base_val[0]
            else:
                val = final_data.get(in_field)
                
            # Apply dynamic normalization requested by config
            if val and norm_type == "E164":
                import re
                if isinstance(val, str):
                    digits = re.sub(r'\D', '', val)
                    val = f"+1{digits}" if len(digits) == 10 else f"+{digits}"
            elif val and norm_type == "canonical":
                if isinstance(val, list):
                    val = [str(s).strip().title() for s in val]
            elif val and norm_type == "ISO-3166" and isinstance(val, dict):
                pass
            
            if not val:
                if is_required:
                    raise ValueError(f"Required field '{out_field}' is missing!")
                
                if global_missing == "null":
                    projected[out_field] = None
                elif global_missing == "error":
                    raise ValueError(f"Field '{out_field}' is missing!")
            else:
                projected[out_field] = val
                
        if self.config.get("include_confidence", False):
            projected["confidence"] = final_data.get("overall_confidence")
            
        if self.config.get("include_provenance", False):
            projected["provenance"] = final_data.get("provenance")
            
        return projected
