from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

class CandidateProfile(BaseModel):
    """
    The sole internal canonical data model. 
    Every parser's output is ultimately mapped into this structure.
    """
    candidate_id: str
    full_name: Optional[str] = None
    emails: List[str] = Field(default_factory=list)
    phones: List[str] = Field(default_factory=list)
    location: Optional[Dict[str, str]] = None
    links: List[str] = Field(default_factory=list)
    headline: Optional[str] = None
    years_experience: Optional[int] = None
    skills: List[str] = Field(default_factory=list)
    experience: List[Dict[str, Any]] = Field(default_factory=list)
    education: List[Dict[str, Any]] = Field(default_factory=list)
    provenance: List[Dict[str, str]] = Field(default_factory=list)
    overall_confidence: float = 0.0
