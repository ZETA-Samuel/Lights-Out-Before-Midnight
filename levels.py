import json
import random

UP, RIGHT, DOWN, LEFT = 0,1,2,3

# Open sides of each shape as drawn in its PNG, before any rotation

BASE = {
    'source': {RIGHT},
    'corner': {RIGHT, DOWN},
    'straight': {UP, DOWN},
    'tee': {LEFT, RIGHT, DOWN},
    'cross': {UP, RIGHT, DOWN, LEFT},
    'end': {DOWN},
    'empty': set(),

    # Tiled GID -> shape
}

GIDS = {
    # 1: 'corner',
    # 2: 'straight',
    1: 'corner',
    2: 'straight',
    3: 'corner',
    4: 'straight',
    5: 'end',
    6: 'end',
    7: 'source',
    8: 'cross',
    10: 'tee',
    11: 'tee',
    12: 'empty',

}

FLIP_H, FLIP_V, FLIP_D = 0x80000000, 0x40000000, 0x20000000

def turned(sides, turns):
    return {(s + turns) % 4 for s in sides}

def decode(raw):
    """Turn a raw Tiled number into (shape, clockwise quarter turns)."""
    gid = raw & 0x0FFFFFFF

    if gid not in GIDS:
        raise ValueError(f"Unknown GID {gid}: add it to GIDS in levels.py")
    name = GIDS[gid]
    sides = BASE[name]

    # Tiled applies the diagonal flip first, then horizontal, then vertical
    if raw & FLIP_D:
        sides = {{UP: LEFT, LEFT: UP, RIGHT: DOWN, DOWN: RIGHT}[s] for s in sides}

    if raw & FLIP_H:
        sides = {{LEFT: RIGHT, RIGHT: LEFT}.get(s, s) for s in sides}

    if raw & FLIP_V:
        sides = {{UP: DOWN, DOWN: UP}.get(s,s) for s in sides}

    turns = next(t for t in range(4) if turned(BASE[name], t) == sides)
    return name,turns

def load_level(path, level, scramble=True):
    with open(path) as f:
        data = json.load(f)

    layers = [l for l in data['layers'] if l['type'] == 'tilelayer' and l.get('name') != 'background']
    layer = layers[level - 1]   # level 1 = bottom layer in Tiled

    tiles = {}

    for i, raw in enumerate(layer['data']):
        if raw == 0:
            continue

        pos = (i % layer['width'], i // layer['width'])
        name, turns = decode(raw)
        if scramble and name != 'source':
            turns = random.randrange(4)
        tiles[pos] = [name, turns]

    return tiles