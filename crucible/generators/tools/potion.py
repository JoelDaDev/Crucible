from typing import Annotated, Literal

from pydantic import Field

from ...models import Model
from ..common import compact, full_id


class PotionEffect(Model):
    id: str = "minecraft:speed"
    duration: int = Field(30, ge=1, le=3599)  # seconds
    amplifier: int = Field(0, ge=0, le=9)     # 0 = level I
    showParticles: bool = True
    ambient: bool = False


class PotionInput(Model):
    potionType: Literal[
        "minecraft:potion", "minecraft:splash_potion",
        "minecraft:lingering_potion", "minecraft:tipped_arrow",
    ] = "minecraft:potion"
    target: str = "@s"
    count: int = Field(1, ge=1, le=99)
    useColor: bool = False
    colorHex: Annotated[str, Field(pattern=r"^#[0-9a-fA-F]{6}$")] = "#c060ff"  # used when useColor
    customName: str = ""  # "" = omit
    effects: list[PotionEffect] = Field(default_factory=list)


def generate(data: PotionInput) -> str:
    """Return a /give command for the potion."""
    contents = {}
    if data.useColor:
        contents["custom_color"] = int(data.colorHex[1:], 16)
    effects = [
        {
            "id": full_id(effect.id),
            "duration": effect.duration * 20,  # ticks
            "amplifier": effect.amplifier,
            "ambient": effect.ambient,
            "show_particles": effect.showParticles,
        }
        for effect in data.effects
        if effect.id.strip()
    ]
    if effects:
        contents["custom_effects"] = effects

    components = {}
    if contents:
        components["potion_contents"] = contents
    if effects and data.potionType in ("minecraft:lingering_potion", "minecraft:tipped_arrow"):
        components["potion_duration_scale"] = 1.0  # by default these shorten the effects
    if data.customName:
        components["custom_name"] = {"text": data.customName, "italic": False}

    details = ",".join(f"{key}={compact(value)}" for key, value in components.items())
    item = f"{data.potionType}[{details}]" if details else data.potionType
    return f"/give {data.target.strip() or '@s'} {item} {data.count}"
