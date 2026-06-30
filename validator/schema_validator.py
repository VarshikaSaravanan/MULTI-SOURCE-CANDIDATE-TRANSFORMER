from pydantic import create_model
from typing import Dict, Any, List

class SchemaValidator:
    """
    Validates final JSON using Pydantic. 
    Rejects invalid output dynamically based on the projection configuration.
    """
    def validate(self, final_data: Dict[str, Any], config: Dict[str, Any]) -> bool:
        fields = {}
        fields_config = config.get("Fields", [])
        
        for field in fields_config:
            f = field.get("path")
            is_required = field.get("required", False)
            
            if is_required:
                fields[f] = (Any, ...)
            else:
                fields[f] = (Any, None)
                
        if config.get("include_confidence"):
            fields["confidence"] = (float, None)
            
        if config.get("include_provenance"):
            fields["provenance"] = (List[Dict[str, Any]], None)
                
        DynamicModel = create_model('FinalOutputModel', **fields)
        
        try:
            # Validate output against dynamically generated pydantic model
            DynamicModel.model_validate(final_data)
            return True
        except Exception as e:
            raise ValueError(f"Schema validation failed: {e}")
