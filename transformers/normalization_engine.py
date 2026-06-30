import re
from typing import Dict, Any, List

class NormalizationEngine:
    """
    Responsible ONLY for cleaning data.
    - Normalize phone numbers (E164)
    - Normalize skills
    - Trim whitespace
    No merge logic here.
    """
    def normalize(self, canonical_data: Dict[str, Any]) -> Dict[str, Any]:
        if "phones" in canonical_data:
            canonical_data["phones"] = self._normalize_phones(canonical_data["phones"])
        
        if "skills" in canonical_data:
            canonical_data["skills"] = self._normalize_skills(canonical_data["skills"])
            
        if "full_name" in canonical_data and canonical_data["full_name"]:
            canonical_data["full_name"] = canonical_data["full_name"].strip()
            
        if "experience" in canonical_data:
            for exp in canonical_data["experience"]:
                if "start_date" in exp:
                    exp["start_date"] = self._normalize_date(exp["start_date"])
                if "end_date" in exp:
                    exp["end_date"] = self._normalize_date(exp["end_date"])
                    
        return canonical_data
        
    def _normalize_phones(self, phones: List[str]) -> List[str]:
        normalized = []
        for p in phones:
            if not p:
                continue
            digits = re.sub(r'\D', '', p)
            if len(digits) >= 10:
                if len(digits) == 10:
                    normalized.append(f"+1{digits}")
                else:
                    normalized.append(f"+{digits}")
        return list(set(normalized))
        
    def _normalize_skills(self, skills: List[str]) -> List[str]:
        normalized = []
        for s in skills:
            if not s:
                continue
            s_clean = s.strip().lower()
            if s_clean in ["js", "java script"]:
                s_clean = "javascript"
            normalized.append(s_clean.title())
        return list(set(normalized))
        
    def _normalize_date(self, date_str: str) -> str:
        if not date_str:
            return ""
        # Simple regex to catch YYYY-MM-DD or YYYY-MM
        match = re.search(r'(\d{4})[-/]?(\d{2})', date_str)
        if match:
            return f"{match.group(1)}-{match.group(2)}"
        return date_str
