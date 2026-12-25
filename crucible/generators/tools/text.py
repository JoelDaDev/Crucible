from typing import Annotated, Literal

from pydantic import Field

from ...models import Model
from ..common import compact


class TextSegment(Model):
    text: str = ""
    color: Literal[
        "white", "yellow", "gold", "red", "dark_red", "light_purple", "dark_purple",
        "aqua", "dark_aqua", "blue", "dark_blue", "green", "dark_green",
        "gray", "dark_gray", "black", "__hex__",
    ] = "white"
    hexColor: Annotated[str, Field(pattern=r"^#[0-9a-fA-F]{6}$")] = "#ffffff"  # used when color is "__hex__"
    bold: bool = False
    italic: bool = False
    underlined: bool = False
    strikethrough: bool = False
    obfuscated: bool = False


class TextInput(Model):
    cmdType: Literal["tellraw", "title", "subtitle", "actionbar"] = "tellraw"
    target: str = "@s"
    segments: list[TextSegment] = Field(default_factory=list)


STYLES = ("bold", "italic", "underlined", "strikethrough", "obfuscated")


def generate(data: TextInput) -> str:
    """Return a /tellraw or /title command for the text."""
    parts = []
    for segment in data.segments:
        if not segment.text:
            continue
        part = {"text": segment.text, "color": segment.hexColor if segment.color == "__hex__" else segment.color}
        part.update({style: True for style in STYLES if getattr(segment, style)})
        parts.append(part)

    # In a list, the first entry passes its style on to the rest, so that has to be a blank one.
    text = compact(["", *parts] if len(parts) > 1 else parts[0] if parts else "")
    target = data.target.strip() or "@s"
    if data.cmdType == "tellraw":
        return f"/tellraw {target} {text}"
    return f"/title {target} {data.cmdType} {text}"
