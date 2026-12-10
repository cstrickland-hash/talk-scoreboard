"""Public display-name overrides (ci/display_name_overrides.json). Christopher, Dec 9 2026 t7412u."""
import json, os
_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "display_name_overrides.json")
try:
    _D = json.load(open(_PATH))
except Exception:
    _D = {}
BY_ID = {int(k): v for k, v in (_D.get("by_fub_user_id") or {}).items()}
BY_NAME = dict(_D.get("by_name") or {})

def display_name(name, uid=None):
    """Display name for an agent: id override first, then name override, else the name unchanged."""
    try:
        if uid is not None and int(uid) in BY_ID:
            return BY_ID[int(uid)]
    except (TypeError, ValueError):
        pass
    return BY_NAME.get(name, name)
