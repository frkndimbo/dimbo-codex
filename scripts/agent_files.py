"""File transactions shared by the installer and the local agent adapter."""

import hashlib
import json
import os
import re
import tempfile
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path: Path) -> bytes | None:
    require(path.resolve() == path.absolute(), f"refusing redirected path: {path}")
    if not path.exists():
        return None
    require(path.is_file(), f"not a regular file: {path}")
    return path.read_bytes()


def fingerprint(content):
    return None if content is None else hashlib.sha256(content).hexdigest()


@dataclass(frozen=True)
class Change:
    path: Path
    before: bytes | None
    after: bytes | None
    mode: int = 0o600

    def verify(self):
        require(read(self.path) == self.before, f"target changed: {self.path}")

    def publish(self):
        self.verify()
        if self.after is None:
            self.path.unlink()
            return
        self.path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        with tempfile.NamedTemporaryFile(dir=self.path.parent, delete=False) as handle:
            temp = Path(handle.name)
            try:
                handle.write(self.after)
                handle.flush()
                os.fsync(handle.fileno())
                handle.close()
                temp.chmod(self.mode)
                self.verify()
                os.replace(temp, self.path)
            finally:
                handle.close()
                temp.unlink(missing_ok=True)


def preview(changes):
    records = []
    for item in changes:
        if item.before != item.after:
            action = "create" if item.before is None else "update"
            print(action if item.after is not None else "remove", item.path)
        records.append([str(item.path), fingerprint(item.before), fingerprint(item.after), item.mode])
    token = fingerprint(json.dumps(records).encode())[:20]
    print("preview:", token)
    return token


def commit(home, changes, operation):
    pending = [item for item in changes if item.before != item.after]
    if not pending:
        print("up to date")
        return
    require(len({item.path for item in changes}) == len(changes), "duplicate targets")
    root = home / "backups" / "agent-config"
    require(root.resolve() == root.absolute(), "redirected backup directory")
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    lock = root / ".lock"
    lock.mkdir(mode=0o700)
    try:
        for item in changes:
            item.verify()
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        folder = root / stamp
        folder.mkdir(mode=0o700)
        records = []
        undo = []
        for index, item in enumerate(pending):
            mode = item.path.stat().st_mode & 0o777 if item.before is not None else 0o600
            if item.before is not None:
                Change(folder / str(index), None, item.before).publish()
            records.append({"path": str(item.path), "mode": mode,
                            "before": fingerprint(item.before), "after": fingerprint(item.after)})
            undo.append(Change(item.path, item.after, item.before, mode))
        metadata = json.dumps({"operation": operation, "files": records}, indent=2).encode()
        Change(folder / "snapshot.json", None, metadata).publish()
        print("snapshot:", stamp)
        applied = []
        try:
            for item, inverse in zip(pending, undo, strict=True):
                item.publish()
                applied.append(inverse)
            for item in changes:
                require(read(item.path) == item.after, f"verification failed: {item.path}")
        except BaseException as failure:
            failed = []
            for inverse in reversed(applied):
                try:
                    inverse.publish()
                except (OSError, ValueError):
                    failed.append(str(inverse.path))
            if failed:
                raise ValueError(f"recovery incomplete: {failed}; snapshot {stamp}") from failure
            raise
    finally:
        lock.rmdir()


def rollback(home, stamp, targets):
    require(re.fullmatch(r"[0-9]{8}T[0-9]{12}Z", stamp), "invalid snapshot ID")
    folder = home / "backups" / "agent-config" / stamp
    metadata = json.loads(read(folder / "snapshot.json") or b"{}")
    require(metadata.get("operation") in targets, "unknown snapshot or operation")
    allowed = targets[metadata["operation"]]
    changes = []
    for index, record in enumerate(metadata["files"]):
        path = Path(record["path"])
        require(path in allowed, "snapshot target outside managed set")
        content = read(folder / str(index))
        require(fingerprint(content) == record["before"], "snapshot corrupted")
        current = read(path)
        if current == content:
            continue
        require(fingerprint(current) == record["after"], f"local changes: {path}")
        changes.append(Change(path, current, content, record["mode"] & 0o777))
    commit(home, changes, metadata["operation"])
