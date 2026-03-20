import json
import os
from typing import Dict, Any, List

class SiteProfile:
    def __init__(self, config_path: str):
        with open(config_path, 'r') as f:
            data = json.load(f)
        
        self.site_name = data.get("site_name", "Unknown Site")
        self.url = data.get("url")
        self.login_url = data.get("login_url")
        self.selectors = data.get("selectors", {})
        self.field_mapping = data.get("field_mapping", {})
        self.required_fields = data.get("required_fields", ["id"])
        self.aliases = data.get("aliases", {})

    def get_selector(self, field_key: str) -> str:
        return self.field_mapping.get(field_key)

    @staticmethod
    def list_profiles(configs_dir: str) -> List[str]:
        return [f for f in os.listdir(configs_dir) if f.endswith('.json')]
