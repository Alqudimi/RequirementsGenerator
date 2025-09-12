
import json
import yaml
import toml
import os
import logging
from typing import Dict, Optional

logger = logging.getLogger("AdvancedDependencyAnalyzer")

def load_config(config_path: Optional[str] = None) -> Dict:
    """تحميل الإعدادات من ملف"""
    default_config = {
        'analysis': {
            'deep_scan': True,
            'security_scan': True,
            'performance_profile': False,
            'license_check': True
        },
        'cache': {
            'enabled': True,
            'ttl': 86400
        },
        'output': {
            'formats': ['json', 'html'],
            'detailed_report': True
        }
    }
    
    if config_path and os.path.exists(config_path):
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                if config_path.endswith('.json'):
                    return {**default_config, **json.load(f)}
                elif config_path.endswith('.yaml') or config_path.endswith('.yml'):
                    return {**default_config, **yaml.safe_load(f)}
                elif config_path.endswith('.toml'):
                    return {**default_config, **toml.load(f)}
        except Exception as e:
            logger.warning(f"Failed to load config: {e}")
    
    return default_config


