import urllib.request
import urllib.error
import json
from typing import Dict, Any, Optional

class GitHubParser:
    """
    Calls GitHub REST API to fetch a user profile.
    Extracts profile information and returns a raw dictionary.
    No merge, no normalization.
    """
    def __init__(self):
        self.base_url = "https://api.github.com/users/"

    def parse(self, username: str) -> Optional[Dict[str, Any]]:
        url = f"{self.base_url}{username}"
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Candidate-Transformer-App'})
            with urllib.request.urlopen(req) as response:
                if response.status == 200:
                    data = response.read()
                    return json.loads(data)
        except urllib.error.URLError as e:
            # Error handling: Continue gracefully if network error / unavailable
            print(f"GitHubParser warning: Could not fetch profile for {username}: {e}")
        except Exception as e:
            print(f"GitHubParser error: {e}")
            
        return None
