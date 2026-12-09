# Jaycraft

A 2D side-scrolling sandbox game written in Python with pygame-ce. You mine, build, craft and survive in a generated world. Your goal is to find the Goal block and break it.

## Features

- **Generated world** with plains, hills, mountains, desert and ocean biomes, plus caves, ores (coal, iron, redstone, diamond), trees and flowing water
- **Mining and building:** blocks take time to break, and better pickaxes break them faster. Some blocks need a strong enough tool.
- **Crafting** at a crafting table, and **smelting** in a furnace that burns fuel
- **Lighting:** torches and other light sources light up caves. Torches and ladders need a block to rest on.
- **Ladders and platforms** for getting around
- **Mobs:** pigs (food) and zombies (hostile), with knockback and drops
- **Hunger:** eat food to stay alive
- **Berries:** jump berries and speed berries give you a boost
- **Compass:** points toward the Goal block

## Setup

Requires Python 3.

```zsh
git clone https://github.com/jace-ctrl/minecraft-2d.git
cd minecraft_final_collab
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

## Controls

| Action | Keys |
|---|---|
| Move | `A` / `D` or `←` / `→` |
| Jump / climb up a ladder | `Space`, `W` or `↑` |
| Crouch / climb down a ladder | `Shift`, `S` or `↓` |
| Break a block / attack | Left click |
| Place a block / use an item / eat | Right click |
| Open a crafting table or furnace | Right click on it |
| Choose a hotbar slot | `1`–`9` |
| Open / close the inventory | `E` (or `Esc` to close) |
| Move an item to a hotbar slot | Hover over it in the inventory, then press `1`–`9` |
| Show coordinates | Hold `P` |

## Goal

Find the Goal block somewhere in the world. Hold the compass to see which way it is. You can only break it with a top-tier pickaxe, so mine down for diamonds first.

## Project layout

```
main.py            game loop, input, mining and placing
settings.py        all tunable values: blocks, biomes, recipes, mobs, speeds
make_textures.py   generates the basic block textures
src/               world, player, mobs, inventory, hotbar, camera, music
art/               Blender files and scripts that render the mob sprites
public/            textures, audio and fonts
```

Most of the balancing (break times, recipes, mob spawns, hunger and so on) lives in `settings.py`.