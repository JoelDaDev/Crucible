"""The generator registry.

Order matters: this is the order the generators run in during an export. Apart from
`pack`, each key is also the name of the Project list handed to that generator.
"""

from . import blocks, equipment, items, paintings, pack, recipes, structures

GENERATORS = [
    ("pack", pack),
    ("blocks", blocks),
    ("items", items),
    ("recipes", recipes),
    ("paintings", paintings),
    ("structures", structures),
    ("equipmentSets", equipment),
]
