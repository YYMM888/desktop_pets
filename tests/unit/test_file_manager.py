"""Unit tests for FileManager."""

import json
import threading
from pathlib import Path

import pytest

from backend.core.file_manager import FileManager
from backend.core.exceptions import FileCorruptedError, StateLockError


class TestFileManagerRead:
    def test_read_json_returns_none_for_missing_file(self, file_manager: FileManager):
        result = file_manager.read_json("nonexistent.json")
        assert result is None

    def test_read_json_parses_valid_json(self, file_manager: FileManager):
        data = {"key": "value", "number": 42}
        path = file_manager.resolve_path("test.json")
        path.write_text(json.dumps(data), encoding="utf-8")

        result = file_manager.read_json("test.json")
        assert result == data

    def test_read_json_handles_empty_file(self, file_manager: FileManager):
        path = file_manager.resolve_path("empty.json")
        path.write_text("", encoding="utf-8")

        result = file_manager.read_json("empty.json")
        assert result is None

    def test_read_json_handles_whitespace_only(self, file_manager: FileManager):
        path = file_manager.resolve_path("spaces.json")
        path.write_text("   \n  ", encoding="utf-8")

        result = file_manager.read_json("spaces.json")
        assert result is None

    def test_read_json_raises_on_corrupt(self, file_manager: FileManager):
        path = file_manager.resolve_path("corrupt.json")
        path.write_text("{invalid json content", encoding="utf-8")

        with pytest.raises(FileCorruptedError):
            file_manager.read_json("corrupt.json")

    def test_corrupt_file_gets_backed_up(self, file_manager: FileManager):
        path = file_manager.resolve_path("corrupt.json")
        path.write_text("{bad", encoding="utf-8")

        with pytest.raises(FileCorruptedError):
            file_manager.read_json("corrupt.json")

        backups = list(file_manager._backups_dir.glob("corrupt_*.json.bak"))
        assert len(backups) == 1

    def test_read_json_list(self, file_manager: FileManager):
        data = [1, 2, 3]
        path = file_manager.resolve_path("list.json")
        path.write_text(json.dumps(data), encoding="utf-8")

        result = file_manager.read_json("list.json")
        assert result == data


class TestFileManagerWrite:
    def test_write_json_creates_file(self, file_manager: FileManager):
        data = {"hello": "world"}
        file_manager.write_json("new.json", data)

        path = file_manager.resolve_path("new.json")
        assert path.exists()
        content = json.loads(path.read_text(encoding="utf-8"))
        assert content == data

    def test_write_json_overwrites_existing(self, file_manager: FileManager):
        file_manager.write_json("test.json", {"old": True})
        file_manager.write_json("test.json", {"new": True})

        result = file_manager.read_json("test.json")
        assert result == {"new": True}

    def test_atomic_write_no_tmp_file_remains(self, file_manager: FileManager):
        file_manager.write_json("test.json", {"data": 1})

        tmp_files = list(file_manager.data_dir.glob("*.tmp"))
        assert len(tmp_files) == 0

    def test_write_json_with_unicode(self, file_manager: FileManager):
        data = {"name": "像素猫", "emoji": "🐱"}
        file_manager.write_json("unicode.json", data)

        result = file_manager.read_json("unicode.json")
        assert result == data


class TestFileManagerDefaults:
    def test_ensure_defaults_creates_from_defaults(
        self, file_manager: FileManager
    ):
        result = file_manager.ensure_defaults("config.json")
        assert result["version"] == 1
        assert result["pet"]["name"] == "Pixel"

    def test_ensure_defaults_preserves_existing(self, file_manager: FileManager):
        custom = {"version": 2, "custom": True}
        file_manager.write_json("config.json", custom)

        result = file_manager.ensure_defaults("config.json")
        assert result == custom

    def test_ensure_defaults_handles_no_default(self, file_manager: FileManager):
        result = file_manager.ensure_defaults("unknown.json")
        assert result == {}

    def test_ensure_defaults_recovers_from_corrupt(self, file_manager: FileManager):
        path = file_manager.resolve_path("config.json")
        path.write_text("{corrupt!", encoding="utf-8")

        result = file_manager.ensure_defaults("config.json")
        assert result["version"] == 1


class TestFileManagerLocking:
    def test_write_json_locked(self, file_manager: FileManager):
        data = {"locked": True}
        file_manager.write_json_locked("locked.json", data)

        result = file_manager.read_json("locked.json")
        assert result == data

    def test_concurrent_writes_do_not_corrupt(self, file_manager: FileManager):
        errors = []

        def writer(n: int):
            try:
                for i in range(20):
                    file_manager.write_json_locked("shared.json", {"writer": n, "i": i})
            except Exception as e:
                errors.append(e)

        threads = [threading.Thread(target=writer, args=(n,)) for n in range(5)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        assert len(errors) == 0
        result = file_manager.read_json("shared.json")
        assert result is not None
        assert "writer" in result

    def test_file_exists(self, file_manager: FileManager):
        assert not file_manager.file_exists("nope.json")
        file_manager.write_json("exists.json", {})
        assert file_manager.file_exists("exists.json")

    def test_delete_file(self, file_manager: FileManager):
        file_manager.write_json("delete_me.json", {"x": 1})
        file_manager.delete_file("delete_me.json")
        assert not file_manager.file_exists("delete_me.json")
