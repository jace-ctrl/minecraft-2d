from settings import (
    DIAMOND_PICKAXE, DIAMOND_SWORD, DIAMOND_AXE, COMPASS,
    COOKED_PORKCHOP, PLATFORM, TORCH, LADDER, MAX_STACK,
    SPEED_BERRY, JUMP_BERRY,
    DIAMOND_HELMET, DIAMOND_CHESTPLATE, DIAMOND_LEGGINGS, DIAMOND_BOOTS,
)

# (item, how many). Goes into the hotbar first, then the main inventory.
GOD_ITEMS = [
    (DIAMOND_SWORD, 1),
    (DIAMOND_PICKAXE, 1),
    (DIAMOND_AXE, 1),
    (COMPASS, 1),
    (COOKED_PORKCHOP, MAX_STACK),
    (PLATFORM, MAX_STACK),
    (TORCH, MAX_STACK),
    (LADDER, MAX_STACK),
    (SPEED_BERRY, MAX_STACK),
    (JUMP_BERRY, MAX_STACK),
]

# same order as ARMOR_SLOTS: helmet, chestplate, leggings, boots
GOD_ARMOR = [DIAMOND_HELMET, DIAMOND_CHESTPLATE, DIAMOND_LEGGINGS, DIAMOND_BOOTS]


def give_god_gear(inventory):
    for item, count in GOD_ITEMS:
        inventory.move_into(item, count, range(36))   # anything that doesn't fit is skipped
    # [:] keeps the same list, so player.armor (which points at it) sees the change
    inventory.armor[:] = GOD_ARMOR
    inventory.armor_counts[:] = [1] * 4
