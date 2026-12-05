import pickle
import os
from pathlib import Path
from typing import Dict, Any, Optional, List
from datetime import datetime
from ai.config import config


class QTableMemory:

    def __init__(self) -> None:
        self._config = config.path
        self._path = Path(self._config.qtable_path)
        self._metadata_path = Path(f"{self._config.DATA_DIR}/qtable_metadata.pkl")
        self._metadata: Dict[str, Any] = {}
        self._load_metadata()

    def _load_metadata(self) -> None:
        if self._metadata_path.exists():
            try:
                with open(self._metadata_path, "rb") as f:
                    self._metadata = pickle.load(f)
            except Exception:
                self._metadata = {}

    def _save_metadata(self) -> None:
        try:
            self._metadata_path.parent.mkdir(exist_ok=True)
            with open(self._metadata_path, "wb") as f:
                pickle.dump(self._metadata, f)
        except Exception:
            pass

    def _ensure_directory(self) -> None:
        self._path.parent.mkdir(exist_ok=True)

    def exists(self) -> bool:

        return self._path.exists() and self._path.stat().st_size > 0

    def load(self) -> Dict[int, Dict[int, float]]:

        if not self.exists():
            return {}

        try:
            with open(self._path, "rb") as file:
                q_table = pickle.load(file)


            if not isinstance(q_table, dict):
                return {}


            self._metadata["last_loaded"] = datetime.now().isoformat()
            self._metadata["states_count"] = len(q_table)
            self._save_metadata()

            return q_table

        except (pickle.UnpicklingError, EOFError, FileNotFoundError) as e:

            self._metadata["load_error"] = str(e)
            self._metadata["last_error"] = datetime.now().isoformat()
            self._save_metadata()
            return {}
        except Exception as e:
            self._metadata["load_error"] = str(e)
            self._save_metadata()
            return {}

    def save(self, q_table: Dict[int, Dict[int, float]]) -> bool:

        if not q_table:
            return False

        try:
            self._ensure_directory()

            with open(self._path, "wb") as file:
                pickle.dump(q_table, file, protocol=pickle.HIGHEST_PROTOCOL)


            self._metadata["last_saved"] = datetime.now().isoformat()
            self._metadata["states_count"] = len(q_table)
            self._metadata["total_actions"] = sum(len(actions) for actions in q_table.values())
            self._metadata["save_size_bytes"] = self._path.stat().st_size
            self._save_metadata()

            return True

        except Exception as e:
            self._metadata["save_error"] = str(e)
            self._save_metadata()
            return False

    def clear(self) -> bool:

        success = True

        try:
            if self._path.exists():
                self._path.unlink()
        except Exception:
            success = False

        try:
            if self._metadata_path.exists():
                self._metadata_path.unlink()
        except Exception:
            pass

        self._metadata = {}

        return success

    def get_statistics(self, q_table: Optional[Dict[int, Dict[int, float]]] = None) -> Dict[str, Any]:

        if q_table is None:
            q_table = self.load()

        total_actions = 0
        max_actions = 0
        min_actions = float('inf')
        total_q_sum = 0.0

        for state, actions in q_table.items():
            action_count = len(actions)
            total_actions += action_count
            max_actions = max(max_actions, action_count)
            min_actions = min(min_actions, action_count) if actions else 0
            total_q_sum += sum(actions.values())

        stats = {
            "states": len(q_table),
            "total_actions": total_actions,
            "avg_actions_per_state": total_actions / len(q_table) if q_table else 0,
            "max_actions_per_state": max_actions if q_table else 0,
            "min_actions_per_state": min_actions if q_table != {} else 0,
            "avg_q_value": total_q_sum / total_actions if total_actions > 0 else 0.0,
            "file_exists": self.exists(),
            "file_path": str(self._path),
            "file_size_bytes": self._path.stat().st_size if self.exists() else 0
        }


        stats.update({
            "last_saved": self._metadata.get("last_saved", None),
            "last_loaded": self._metadata.get("last_loaded", None),
            "save_count": self._metadata.get("save_count", 0)
        })

        return stats

    def export_to_list(self, q_table: Dict[int, Dict[int, float]]) -> List[Dict[str, Any]]:

        rows = []

        for state, actions in q_table.items():
            for action, q_value in actions.items():
                rows.append({
                    "state": state,
                    "action": action,
                    "q_value": round(q_value, 4)
                })


        rows.sort(key=lambda x: (x["state"], x["action"]))

        return rows

    def export_to_dataframe(self, q_table: Dict[int, Dict[int, float]]) -> List[List[Any]]:

        rows = []

        for state, actions in q_table.items():
            for action, q_value in actions.items():
                rows.append([state, action, round(q_value, 4)])

        rows.sort(key=lambda x: (x[0], x[1]))

        return rows

    def get_file_info(self) -> Dict[str, Any]:

        info = {
            "exists": self.exists(),
            "path": str(self._path),
            "directory": str(self._path.parent),
            "metadata_path": str(self._metadata_path)
        }

        if self.exists():
            stat = self._path.stat()
            info.update({
                "size_bytes": stat.st_size,
                "size_kb": round(stat.st_size / 1024, 2),
                "size_mb": round(stat.st_size / (1024 * 1024), 2),
                "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                "created": datetime.fromtimestamp(stat.st_ctime).isoformat()
            })

        return info

    def backup(self) -> Optional[str]:

        if not self.exists():
            return None

        try:
            backup_dir = Path(f"{self._config.DATA_DIR}/backups")
            backup_dir.mkdir(exist_ok=True)

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_path = backup_dir / f"qtable_backup_{timestamp}.pkl"


            import shutil
            shutil.copy2(self._path, backup_path)

            return str(backup_path)

        except Exception:
            return None

    def restore_backup(self, backup_path: str) -> bool:

        backup = Path(backup_path)

        if not backup.exists():
            return False

        try:
            import shutil
            self._ensure_directory()
            shutil.copy2(backup, self._path)
            return True

        except Exception:
            return False

    def __repr__(self) -> str:

        return f"QTableMemory(path={self._path}, exists={self.exists()})"