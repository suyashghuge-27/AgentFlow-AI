
from pathlib import Path
import shutil

WORKSPACE = (Path(__file__).parent.parent / "demo_workspace").resolve()


def safe_path(relative_path: str) -> Path:
    if not relative_path:
        raise ValueError("Path cannot be empty")

    target = (WORKSPACE / relative_path).resolve()

    if target != WORKSPACE and WORKSPACE not in target.parents:
        raise ValueError("Access outside demo_workspace is not allowed")

    return target


def list_files(source: str = ""):
    folder = safe_path(source) if source else WORKSPACE

    if not folder.is_dir():
        raise ValueError("Folder does not exist")

    return [
        {
            "name": item.name,
            "type": "folder" if item.is_dir() else "file"
        }
        for item in folder.iterdir()
    ]


def list_files_recursive():
    """
    List all files inside demo_workspace, including subfolders.
    Returns paths relative to the workspace root.
    """
    return [
        {
            "name": item.name,
            "path": item.relative_to(WORKSPACE).as_posix(),
            "type": "folder" if item.is_dir() else "file"
        }
        for item in WORKSPACE.rglob("*")
    ]

def create_folder(destination: str):
    folder = safe_path(destination)

    if folder.exists():
        raise FileExistsError("Folder already exists")

    folder.mkdir(parents=True)
    return {"created": str(folder.relative_to(WORKSPACE))}


def move_file(source: str, destination: str):
    src = safe_path(source)
    dest = safe_path(destination)

    if not src.is_file():
        raise ValueError("Source file does not exist")

    if dest.exists():
        raise FileExistsError("Destination already exists")

    if not dest.parent.is_dir():
        raise ValueError("Destination folder does not exist")

    shutil.move(str(src), str(dest))

    return {"moved": str(dest.relative_to(WORKSPACE))}


def create_file(destination: str, content: str = ""):
    file_path = safe_path(destination)

    if file_path.exists():
        raise FileExistsError("File already exists")

    if not file_path.parent.is_dir():
        raise ValueError("Parent folder does not exist")

    file_path.write_text(content, encoding="utf-8")

    return {"created": str(file_path.relative_to(WORKSPACE))}
