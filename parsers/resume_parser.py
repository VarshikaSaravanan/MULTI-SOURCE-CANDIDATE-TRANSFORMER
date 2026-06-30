import re
from typing import Dict, Any, Optional

class ResumeParser:
    """
    Parses a plain text resume file using deterministic regex and keywords.
    """
    # Simple hardcoded list for demonstration
    KNOWN_SKILLS = ["python", "javascript", "java", "c++", "sql", "react", "aws", "docker", "sde"]

    def parse(self, filepath: str) -> Optional[Dict[str, Any]]:
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
                
            # Deterministic Regex Extractors
            emails = re.findall(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+', content)
            phones = re.findall(r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', content)
            
            # Extract skills by checking keywords against lowercase content
            content_lower = content.lower()
            found_skills = []
            for skill in self.KNOWN_SKILLS:
                if re.search(r'\b' + re.escape(skill) + r'\b', content_lower):
                    found_skills.append(skill.title())
                    
            return {
                "emails": list(set(emails)),
                "phones": list(set(phones)),
                "skills": found_skills
            }
        except Exception as e:
            print(f"ResumeParser warning: Could not read {filepath}: {e}")
            return None
