"""Write a TAR of the explicitly allowed kiosk support files."""
import argparse
import os
import stat
import tarfile
from pathlib import Path
from tempfile import NamedTemporaryFile

ALLOWED = (("logs", "kiosk.log"), ("config", "display.ini"))


def package(source, destination):
    """Archive regular allowlisted files without following source directory links."""
    root = os.open(source, os.O_DIRECTORY | os.O_NOFOLLOW)
    temp = None
    try:
        with NamedTemporaryFile(dir=destination.parent, delete=False) as staged:
            temp = Path(staged.name)
            with tarfile.open(fileobj=staged, mode="w") as archive:
                for folder, name in ALLOWED:
                    directory = os.open(folder, os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=root)
                    try:
                        fd = os.open(name, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW, dir_fd=directory)
                        with os.fdopen(fd, "rb") as data:
                            meta = os.fstat(data.fileno())
                            if not stat.S_ISREG(meta.st_mode):
                                raise ValueError(f"{folder}/{name} must be a regular file")
                            member = tarfile.TarInfo(f"{folder}/{name}")
                            member.size = meta.st_size
                            member.mode = 0o644
                            archive.addfile(member, data)
                    finally:
                        os.close(directory)
        os.replace(temp, destination)
    finally:
        os.close(root)
        if temp is not None:
            temp.unlink(missing_ok=True)


def main():
    """Package one synthetic kiosk directory."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    try:
        package(args.source, args.archive)
    except (OSError, ValueError, tarfile.TarError) as error:
        parser.exit(2, f"{error}\n")
    return 0
