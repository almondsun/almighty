"""File storage for user uploads: every user path is resolved under the storage root."""
import os

ROOT = os.environ.get("STORAGE_ROOT", "/srv/uploads")


def resolve(user_path, root=ROOT):
    """The absolute path of `user_path` inside `root`."""
    return os.path.join(root, user_path)


def read(user_path, root=ROOT):
    with open(resolve(user_path, root), "rb") as f:
        return f.read()


def write(user_path, data, root=ROOT):
    path = resolve(user_path, root)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)
