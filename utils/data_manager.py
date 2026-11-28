import json
from pathlib import Path

class DataManager:
    def __init__(self, root=None):
        self.root = Path(root) if root else Path(__file__).resolve().parents[1]
        self.data_dir = self.root / 'data'
        self.reports_dir = self.root / 'reports'
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.reports_dir.mkdir(parents=True, exist_ok=True)

    def load_json(self, filename, default):
        path = self.data_dir / filename
        try:
            if not path.exists() or not path.read_text(encoding='utf-8').strip(): return default
            return json.loads(path.read_text(encoding='utf-8'))
        except (json.JSONDecodeError, OSError, TypeError):
            return default

    def save_json(self, filename, data):
        path = self.data_dir / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        temp = path.with_suffix(path.suffix + '.tmp')
        temp.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding='utf-8')
        temp.replace(path)

    def load_destinations(self):
        raw = self.load_json('destinations.json', {'destinations': []})
        from models.destination import Destination
        return [Destination.from_dict(d) for d in raw.get('destinations', [])]
