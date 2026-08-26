import os
import secrets
from typing import Optional
from functools import wraps
from fastapi import HTTPException, status


def generate_request_id() -> str:
    """Generate a unique request ID."""
    return secrets.token_hex(16)


def mask_sensitive_data(data: str, mask_char: str = "*", visible_chars: int = 4) -> str:
    """Mask sensitive data like API keys or tokens."""
    if len(data) <= visible_chars:
        return mask_char * len(data)
    return data[:visible_chars] + mask_char * (len(data) - visible_chars)


def validate_api_key(api_key: Optional[str]) -> bool:
    """Validate API key (placeholder for production implementation)."""
    if not api_key:
        return False
    # In production, implement proper API key validation
    return len(api_key) >= 32


def require_api_key(func):
    """Decorator to require API key authentication."""
    @wraps(func)
    async def wrapper(*args, **kwargs):
        # Implementation would check for API key in headers
        # For now, this is a placeholder
        return await func(*args, **kwargs)
    return wrapper


def sanitize_filename(filename: str) -> str:
    """Sanitize filename to prevent path traversal."""
    # Remove path separators and special characters
    sanitized = filename.replace("/", "").replace("\\", "").replace("..", "")
    # Keep only safe characters
    safe_chars = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.-_")
    sanitized = "".join(c for c in sanitized if c in safe_chars)
    return sanitized
