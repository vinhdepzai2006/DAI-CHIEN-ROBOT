from characters.ax07 import AX07
from characters.base_character import BaseCharacter
from characters.blaze import Blaze
from characters.shade import Shade
from characters.titan import Titan
from characters.volt import Volt

CLASSES = {c.id: c for c in (AX07, Blaze, Volt, Titan, Shade)}


def create_character(char_id, db):
    cls = CLASSES.get(char_id, BaseCharacter)
    return cls(char_id, db.characters[char_id])
