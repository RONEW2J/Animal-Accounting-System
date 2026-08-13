from src.core.deps import get_current_admin, get_current_user, oauth2_scheme

require_admin = get_current_admin

__all__ = ["oauth2_scheme", "get_current_user", "get_current_admin", "require_admin"]
