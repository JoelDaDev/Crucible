import base64
import binascii
from typing import Annotated, Literal

from pydantic import BaseModel, BeforeValidator, ConfigDict, Field, PlainSerializer


def _decode(value):
    if isinstance(value, str):
        try:
            return base64.b64decode(value, validate=True)
        except binascii.Error as exc:
            raise ValueError("not valid base64") from exc
    return value


FileBytes = Annotated[
    bytes,
    BeforeValidator(_decode),
    PlainSerializer(lambda b: base64.b64encode(b).decode("ascii"), return_type=str, when_used="json"),
]

BlockId = Annotated[str, Field(pattern=r"^[a-z_]+$")]      # blocks: no digits
Id = Annotated[str, Field(pattern=r"^[a-z0-9_]+$")]        # everything else
Name = Annotated[str, Field(min_length=1)]

FORMAT_VERSION = 2  # of project files, see migrations.py


class Model(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Asset(Model):
    filename: str
    data: FileBytes  # base64 in JSON, raw bytes in Python


class BlockTextures(Model):
    top: Asset | None = None
    bottom: Asset | None = None
    north: Asset | None = None
    south: Asset | None = None
    east: Asset | None = None
    west: Asset | None = None


class Block(Model):
    id: BlockId
    name: Name
    baseBlock: str = ""       # "" = no base
    drop: str = ""            # "" = drops itself
    placeSound: str = ""      # "" = no override
    directional: bool = False
    luminance: int = Field(0, ge=0, le=15)
    modelType: Literal["block", "custom"] = "block"
    textures: BlockTextures = Field(default_factory=BlockTextures)  # modelType "block"
    texture: Asset | None = None                                    # modelType "custom"
    model: Asset | None = None                                      # modelType "custom"


class Item(Model):
    id: Id
    name: Name
    modelType: Literal["generated", "handheld", "custom"] = "generated"
    texture: Asset | None = None
    model: Asset | None = None  # modelType "custom"
    maxStackSize: int = Field(64, ge=1, le=64)
    rarity: Literal["common", "uncommon", "rare", "epic"] = "common"
    durability: int = Field(0, ge=0)  # 0 = not damageable
    isFood: bool = False
    nutrition: int = Field(4, ge=0)
    saturation: float = Field(1.2, ge=0)
    canAlwaysEat: bool = False


class Recipe(Model):
    id: Id
    name: Name
    type: Literal[
        "shaped", "shapeless", "smelting", "blasting", "smoking",
        "campfire_cooking", "stonecutting", "smithing_transform",
    ] = "shaped"
    result: str = ""
    resultCount: int = Field(1, ge=1)
    pattern: list[str] = Field(default_factory=lambda: [""] * 9, min_length=9, max_length=9)  # row by row
    ingredients: list[str] = Field(default_factory=lambda: [""], min_length=1)
    ingredient: str = ""
    experience: float = Field(0.1, ge=0)
    cookingTime: int = Field(200, ge=1)  # ticks
    smithTemplate: str = ""
    smithBase: str = ""
    smithAddition: str = ""
    smithResult: str = ""


class Painting(Model):
    id: Id
    name: Name
    author: str = ""
    width: int = Field(1, ge=1, le=4)
    height: int = Field(1, ge=1, le=4)
    texture: Asset | None = None


class Structure(Model):
    id: Id
    name: Name
    nbt: Asset | None = None
    step: Literal[
        "raw_generation", "lakes", "local_modifications", "underground_structures",
        "surface_structures", "strongholds", "underground_ores", "underground_decoration",
        "fluid_springs", "vegetal_decoration", "top_layer_modification",
    ] = "surface_structures"
    terrainAdaptation: Literal["none", "beard_thin", "beard_box", "bury", "encapsulate"] = "none"
    startHeight: int = 0
    projectedStart: Literal[
        "motion_blocking", "motion_blocking_no_leaves", "ocean_floor",
        "ocean_floor_worldgen", "world_surface", "world_surface_worldgen",
    ] = "world_surface"
    spacing: int = Field(32, ge=1)
    separation: int = Field(8, ge=0)
    biomes: list[str] = Field(default_factory=list)


class EquipmentSet(Model):
    id: Id
    name: Name
    defenseHelmet: int = Field(2, ge=0, le=20)
    defenseChestplate: int = Field(6, ge=0, le=20)
    defenseLeggings: int = Field(5, ge=0, le=20)
    defenseBoots: int = Field(2, ge=0, le=20)
    toughness: float = Field(0.0, ge=0)
    knockbackResistance: float = Field(0.0, ge=0, le=1)
    durability: int = Field(250, ge=1)
    textureHelmet: Asset | None = None
    textureChestplate: Asset | None = None
    textureLeggings: Asset | None = None
    textureBoots: Asset | None = None
    textureHumanoid: Asset | None = None
    textureHumanoidLeggings: Asset | None = None
    includeHorseArmor: bool = False
    textureHorseArmorItem: Asset | None = None
    textureHorseArmorModel: Asset | None = None
    horseArmorValue: int = Field(5, ge=0, le=20)


class Project(Model):
    formatVersion: int = Field(FORMAT_VERSION, ge=FORMAT_VERSION, le=FORMAT_VERSION)
    name: Name
    namespace: Id
    version: Literal["26.1", "26.2", "26.3", "26.4"] = "26.1"
    author: str = ""
    description: str = ""
    blocks: list[Block] = Field(default_factory=list)
    items: list[Item] = Field(default_factory=list)
    recipes: list[Recipe] = Field(default_factory=list)
    paintings: list[Painting] = Field(default_factory=list)
    structures: list[Structure] = Field(default_factory=list)
    equipmentSets: list[EquipmentSet] = Field(default_factory=list)
