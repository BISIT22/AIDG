from __future__ import annotations

import re
from pathlib import Path
from uuid import uuid4


_SAFE_NAME = re.compile(r'[^A-Za-z0-9._-]+')


def build_safe_session_dir(root: Path, original_name: str) -> Path:
    stem = Path(original_name).stem or 'dataset'
    sanitized = _SAFE_NAME.sub('_', stem)[:60] or 'dataset'
    session_dir = root / f'{sanitized}_{uuid4().hex[:10]}'
    session_dir.mkdir(parents=True, exist_ok=True)
    return session_dir
