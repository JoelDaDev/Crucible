import io
import json
import zipfile
from dataclasses import dataclass, field

from ..models import Project

# version -> (data pack format, resource pack format), each as (major, minor)
PACK_FORMATS = {
    "26.1": ((101, 1), (84, 0)),
    "26.2": ((107, 1), (88, 0)),
    "26.3": ((121, 0), (97, 1)),
    "26.4": ((129, 0), (104, 0)),
}


class PackWriter:
    """Collects the files of one pack in memory. Paths are relative to the pack root."""

    def __init__(self) -> None:
        self.files: dict[str, bytes] = {}

    def write_bytes(self, path: str, content: bytes) -> None:
        if path in self.files:
            raise ValueError(f"{path} was already written")
        self.files[path] = content

    def write_text(self, path: str, content: str) -> None:
        self.write_bytes(path, content.encode("utf-8"))

    def write_json(self, path: str, content) -> None:
        self.write_text(path, json.dumps(content, indent=2, ensure_ascii=False))

    def append_line(self, path: str, line: str) -> None:
        """Add a line to a shared file (e.g. tick.mcfunction), creating it if needed."""
        self.files[path] = self.files.get(path, b"") + line.encode("utf-8") + b"\n"

    def to_zip(self) -> bytes:
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
            for path, content in self.files.items():
                zf.writestr(path, content)
        return buf.getvalue()


@dataclass
class PackContext:
    project: Project
    data: PackWriter = field(default_factory=PackWriter)       # the datapack
    resources: PackWriter = field(default_factory=PackWriter)  # the resource pack

    @property
    def namespace(self) -> str:
        return self.project.namespace

    @property
    def author(self) -> str:
        return self.project.author

    @property
    def data_format(self) -> tuple[int, int]:
        return PACK_FORMATS[self.project.version][0]

    @property
    def resource_format(self) -> tuple[int, int]:
        return PACK_FORMATS[self.project.version][1]
