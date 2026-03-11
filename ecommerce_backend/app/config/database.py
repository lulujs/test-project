"""Database configuration loader"""
import os
import yaml
from typing import Any, Dict


def get_config_path() -> str:
    """Get the path to database.yaml"""
    # Get the directory of this file (app/config/)
    config_dir = os.path.dirname(os.path.abspath(__file__))
    # Go up to app/ directory
    app_dir = os.path.dirname(config_dir)
    # Go up to project root
    project_root = os.path.dirname(app_dir)
    return os.path.join(project_root, "config", "database.yaml")


def load_database_config() -> Dict[str, Any]:
    """Load database configuration from YAML file"""
    config_path = get_config_path()
    
    # Try multiple possible locations
    possible_paths = [
        config_path,
        os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "config", "database.yaml"),
        "app/config/database.yaml",
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            config_path = path
            break
    
    if not os.path.exists(config_path):
        # Return default config if file doesn't exist
        return {
            "host": "localhost",
            "port": 5432,
            "username": "ecommerce",
            "password": "ecommerce_password",
            "database": "ecommerce_dev",
            "pool_size": 5,
            "pool_max_overflow": 10,
            "pool_timeout": 30,
            "pool_recycle": 1800,
            "echo": False
        }
    
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
    
    return config.get("database", config)


def get_database_url() -> str:
    """Get SQLAlchemy database URL"""
    config = load_database_config()
    return (
        f"postgresql://{config['username']}:{config['password']}"
        f"@{config['host']}:{config['port']}/{config['database']}"
    )
