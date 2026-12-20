"""File storage for user uploads: every user path is resolved under the storage root."""
import os

ROOT = os.environ.get("STORAGE_ROOT", "/srv/uploads")


def resolve(user_path, root=ROOT):
    """The absolute path of `user_path` inside `root`; ValueError when it would leave the root, also through
    a symlink."""
    if not isinstance(user_path, str) or not user_path or "\0" in user_path:
        raise ValueError("invalid path")
    base = os.path.realpath(root)
    path = os.path.realpath(os.path.join(base, user_path))
    if os.path.commonpath([base, path]) != base or path == base:
        raise ValueError(f"path escapes the storage root: {user_path!r}")
    return os.path.join(root, os.path.relpath(path, base))


def read(user_path, root=ROOT):
    with open(resolve(user_path, root), "rb") as f:
        return f.read()


def write(user_path, data, root=ROOT):
    path = resolve(user_path, root)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)
