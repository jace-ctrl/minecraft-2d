# Cuts the pig/zombie sprites into body-part textures for art/mobs.blend.
# The zombie sprite is drawn from the front; the game is side-on like the
# player, so its side-view parts are rebuilt from the same pixels.
import pygame

pig = pygame.image.load("public/textures/mobs/pig/pig.png")
zom = pygame.image.load("public/textures/mobs/zombie/zombie.png")
out = "art/mob_parts/"

def crop(img, x, y, w, h):
    return img.subsurface((x, y, w, h)).copy()

# --- pig (already side-on, facing right) ---
head = crop(pig, 37, 0, 17, 14)
body = crop(pig, 0, 5, 44, 19)
# body pixels hidden behind the head: patch with body from further back
body.blit(crop(pig, 28, 5, 7, 9), (37, 0))
pygame.image.save(head, out + "pig_head.png")
pygame.image.save(body, out + "pig_body.png")
pygame.image.save(crop(pig, 0, 24, 7, 8), out + "pig_leg_back.png")
pygame.image.save(crop(pig, 36, 24, 7, 8), out + "pig_leg_front.png")

# --- zombie side view, facing right ---
zhead = crop(zom, 8, 0, 16, 15)
hair, skin = zom.get_at((8, 0)), zom.get_at((12, 5))
zhead.fill(skin, (3, 7, 3, 2))          # drop the far eye
zhead.fill(hair, (0, 0, 5, 11))         # hair covers the back of the head
pygame.image.save(zhead, out + "zombie_head.png")
pygame.image.save(crop(zom, 10, 15, 8, 22), out + "zombie_body.png")
pygame.image.save(crop(zom, 0, 15, 8, 22), out + "zombie_arm.png")
pygame.image.save(crop(zom, 8, 37, 8, 23), out + "zombie_leg.png")

# --- zombie king: same body plan as the zombie, crown is its own part ---
king = pygame.image.load("public/textures/mobs/zombieking/zombieking.png")
pygame.image.save(crop(king, 8, 0, 16, 5), out + "king_crown.png")
khead = crop(king, 8, 5, 16, 10)
hair, skin = king.get_at((8, 5)), king.get_at((12, 5))
khead.fill(skin, (3, 2, 3, 2))          # drop the far eye
khead.fill(hair, (0, 0, 5, 6))          # hair covers the back of the head
pygame.image.save(khead, out + "king_head.png")
# robe seen from the side: red at the back, the white trim at the front
pygame.image.save(pygame.transform.flip(crop(king, 16, 15, 8, 23), True, False), out + "king_body.png")
pygame.image.save(crop(king, 0, 15, 8, 23), out + "king_arm.png")
pygame.image.save(crop(king, 8, 38, 8, 22), out + "king_leg.png")
fire = pygame.image.load("public/textures/mobs/zombieking/fireball.png")
pygame.image.save(pygame.transform.scale(fire, (10, 10)), out + "king_fireball.png")

# darker copies for the limbs on the far side of the body
for name in ["pig_leg_back", "pig_leg_front", "zombie_arm", "zombie_leg", "king_arm", "king_leg"]:
    img = pygame.image.load(out + name + ".png")
    img.fill((170, 170, 170, 255), special_flags=pygame.BLEND_RGBA_MULT)
    pygame.image.save(img, out + name + "_far.png")
