from typing import Dict, Any

class CanonicalMapper:
    """
    Converts raw outputs from various parsers into the uniform internal structure
    but without cleaning/normalizing yet.
    This layer hides differences between sources.
    """
    
    def map_csv_row(self, row: Dict[str, Any]) -> Dict[str, Any]:
        """Maps raw CSV row to canonical dict."""
        return {
            "_source_name": "Recruiter CSV",
            "full_name": row.get("Name", ""),
            "emails": [row.get("Email")] if row.get("Email") else [],
            "phones": [row.get("Phone")] if row.get("Phone") else [],
            "location": {"city": "", "region": "", "country": ""},
            "links": [],
            "headline": row.get("Title", ""),
            "years_experience": None,
            "skills": [],
            "experience": [{"company": row.get("Company"), "title": row.get("Title")}] if row.get("Company") or row.get("Title") else [],
            "education": []
        }

    def map_github_profile(self, profile: Dict[str, Any]) -> Dict[str, Any]:
        """Maps raw GitHub profile to canonical dict."""
        if not profile:
            return {}
            
        links = []
        html_url = profile.get("html_url")
        if html_url:
            links.append(html_url)
            
        blog = profile.get("blog")
        if blog:
            links.append(blog)

        return {
            "_source_name": "GitHub",
            "full_name": profile.get("name") or profile.get("login", ""),
            "emails": [profile.get("email")] if profile.get("email") else [],
            "phones": [],
            "location": {"city": profile.get("location") or "", "region": "", "country": ""},
            "links": links,
            "headline": profile.get("bio", ""),
            "years_experience": None,
            "skills": [],
            "experience": [{"company": profile.get("company")}] if profile.get("company") else [],
            "education": []
        }

    def map_resume(self, resume_data: Dict[str, Any]) -> Dict[str, Any]:
        """Maps raw Resume data to canonical dict."""
        if not resume_data:
            return {}
            
        return {
            "_source_name": "Resume",
            "full_name": None,
            "emails": resume_data.get("emails", []),
            "phones": resume_data.get("phones", []),
            "location": {"city": "", "region": "", "country": ""},
            "links": [],
            "headline": None,
            "years_experience": None,
            "skills": resume_data.get("skills", []),
            "experience": [],
            "education": []
        }
