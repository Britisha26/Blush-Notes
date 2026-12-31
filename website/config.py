import os
import secrets
from pathlib import Path


def load_secret_key(instance_path):
    """Use SECRET_KEY if set. Otherwise create a private key once and reuse it."""
    if key := os.environ.get('SECRET_KEY'):
        return key
    path = Path(instance_path) / 'secret_key'
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_text(secrets.token_hex(32))
    return path.read_text().strip()
