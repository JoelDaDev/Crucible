"""Converts project files from older versions of Crucible.

`formatVersion` in a project file says how it is structured. Raise `FORMAT_VERSION` in models.py (and
`formatVersion` in frontend/src/defaults.js) when existing files would no longer load or would mean
something else: a field was renamed, removed or changed. A new field with a default doesn't need it.
"""

from collections.abc import Callable

from .models import FORMAT_VERSION


def _remove_is_meat(project: dict) -> None:
    """The field never had an effect: Minecraft decides that by item tag."""
    for item in project.get("items", []):
        if isinstance(item, dict):
            item.pop("isMeat", None)


# format -> function that changes a file's data from that format to the next one, in place. The data
# has not been validated yet, so leave anything unexpected for the validation to report.
MIGRATIONS: dict[int, Callable[[dict], None]] = {
    1: _remove_is_meat,
}


class UnsupportedFormat(ValueError):
    pass


def migrate(project: dict) -> None:
    """Bring a project's data up to the current format, before it is validated."""
    found = project.get("formatVersion", 1)  # the first files had no number
    if type(found) is not int or found < 1:
        raise UnsupportedFormat("formatVersion: Expected a whole number from 1")
    if found > FORMAT_VERSION:
        raise UnsupportedFormat(
            "This project was saved with a newer version of Crucible. Update Crucible to open it."
        )
    for version in range(found, FORMAT_VERSION):
        try:
            MIGRATIONS[version](project)
        except (AttributeError, KeyError, TypeError, ValueError) as exc:
            raise UnsupportedFormat(
                f"This project could not be converted from format {version}. The file may be damaged."
            ) from exc
    project["formatVersion"] = FORMAT_VERSION
