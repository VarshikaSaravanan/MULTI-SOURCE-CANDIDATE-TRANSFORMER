import pytest
import json
from transformers.normalization_engine import NormalizationEngine
from transformers.projection_engine import ProjectionEngine

def test_normalization_engine_dates_and_phones():
    normalizer = NormalizationEngine()
    
    raw_data = {
        "phones": ["(123) 456-7890", "garbage phone", "+1 987 654 3210"],
        "skills": [" js ", "Java Script", "python"],
        "experience": [
            {"company": "Google", "start_date": "2020-05-15", "end_date": "2023/10/01"},
            {"company": "Startup", "start_date": "invalid_date"}
        ]
    }
    
    normalized = normalizer.normalize(raw_data)
    
    # Check Phones (garbage dropped, E164 maintained)
    assert "+11234567890" in normalized["phones"]
    assert "+19876543210" in normalized["phones"]
    
    # Check Skills (js -> JavaScript, title case)
    assert "Javascript" in normalized["skills"] or "JavaScript" in normalized["skills"]
    assert "Python" in normalized["skills"]
    
    # Check Dates (YYYY-MM)
    assert normalized["experience"][0]["start_date"] == "2020-05"
    assert normalized["experience"][0]["end_date"] == "2023-10"
    assert normalized["experience"][1]["start_date"] == "invalid_date"

def test_projection_engine_missing_error():
    config = {
        "Fields": [
            {
                "path": "required_name",
                "from": "full_name",
                "required": True
            }
        ],
        "on_missing": "error"
    }

    engine = ProjectionEngine(config)

    with pytest.raises(ValueError, match="Required field 'required_name' is missing"):
        engine.project({"candidate_id": "123"})


def test_projection_engine_missing_null():
    config = {
        "Fields": [
            {
                "path": "optional_skill",
                "from": "skills",
                "required": False
            }
        ],
        "on_missing": "null"
    }

    engine = ProjectionEngine(config)
    result = engine.project({"candidate_id": "123"})
    assert result["optional_skill"] is None
