import asyncio
import pygame
import random
from levels import load_level, BASE 
from ui import Menu


pygame.init()


width, height = 800, 600

screen = pygame.display.set_mode((width,height))
pygame.display.set_caption('Lights Out B4 Mid-Night')
clock = pygame.time.Clock()

# bg color
bg = 'white'

# rects
rect_1 = pygame.Rect((width/2)-30,(height/2)-15,60,30)

# fonts
stat_font = pygame.font.Font(None, 20)

# importing images
home_page = pygame.image.load('assets/home_page.png')
home_page = pygame.transform.scale(home_page,(800,600)).convert_alpha()

one = pygame.image.load('assets/1.png').convert_alpha()
two = pygame.image.load('assets/2.png').convert_alpha()
three = pygame.image.load('assets/3.png').convert_alpha()
four = pygame.image.load('assets/4.png').convert_alpha()
seven = pygame.image.load('assets/7.png').convert_alpha()

one = pygame.transform.scale(one,(100,100))
two = pygame.transform.scale(two,(100,100))
three = pygame.transform.scale(three,(100,100))
four = pygame.transform.scale(four,(100,100))
seven = pygame.transform.scale(seven, (100,100))

# clockwise degrees needed to make each lit image match its unlit one
three = pygame.transform.rotate(three, -270)   # lit corner
four = pygame.transform.rotate(four, -270)   # lit straight



c = 0
r = 0

row,col = 0,0
# one_rect = one.get_rect(topleft=(r,c))

# orientation 

# for L-shaped
l_shape = ['right','down','left','up']

TILE,COLS,ROWS = 100,8,6
UP, RIGHT, DOWN, LEFT = 0,1,2,3
STEPS = [(0,-1), (1,0),(0,1),(-1,0)]  # (x,y) for each side

def img(file):
    image = pygame.image.load(f'assets/{file}').convert_alpha()
    return pygame.transform.scale(image, (TILE, TILE))

# name : (unpowered image, powered image)
SHAPES = {
    'source': (seven, seven),
    'corner': (one, three),
    'straight': (two, four),
    'tee': (img('TEE_OFF.png'), img('TEE_ON.png')),
    'cross': (img('CROSS_OFF.png'), img('CROSS_ON.png')),
    'end': (img('END_OFF.png'), img('END_ON.png')),
    'empty': (img('empty.png'), img('empty.png')),
}

LEVELS = 11
level = 1
tiles = load_level(f'levels/level{level}.tmj', level)

def open_sides(pos):

    name, turns = tiles[pos]
    return {(side + turns) % 4 for side in BASE[name]}

def find_powered():
    todo = [pos for pos, (name, _) in tiles.items() if name == 'source']
    powered = set(todo)
    while todo:

        x,y = todo.pop()
        for side in open_sides((x,y)):
            dx, dy = STEPS[side]
            nxt = (x + dx, y + dy)

            # the neighbour must have wire facing back

            if nxt in tiles and nxt not in powered and (side + 2) % 4 in open_sides(nxt):
                powered.add(nxt)
                todo.append(nxt)
    return powered

async def main():
    global level, tiles
    menu = Menu(LEVELS)
    solved = False
    running = True
    elapsed_time = 0
    while running:
        dt = clock.tick(60)/1000
        if not menu.frozen:
            elapsed_time += dt
        screen.fill(bg)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            used = menu.handle(event)
            if used:
                if used is not True:    # a level was picked
                    level = used
                    tiles = load_level(f'levels/level{level}.tmj',level)
                    solved = False
                continue

            if event.type == pygame.MOUSEBUTTONDOWN and not solved:
                pos = (event.pos[0] // TILE, event.pos[1] // TILE)
                if pos in tiles and tiles[pos][0] != 'source':
                    tiles[pos][1] = (tiles[pos][1] + 1) % 4

                    # level is solved when every arrow is powered
                    lit = find_powered()
                    if all(p in lit for p, (name,_) in tiles.items() if name == 'end'):
                        solved = True
                        menu.complete(level)

            if event.type == pygame.KEYDOWN and solved:
                if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    if level < LEVELS:
                        level += 1
                        tiles = load_level(f'levels/level{level}.tmj', level)
                        solved = False
                    else:
                        running = False

                
        text = stat_font.render(f"Timer: {elapsed_time:.2f}",True,(0,0,0))

        

        powered = find_powered()
        for (x,y), (name,turns) in tiles.items():
            rect = pygame.Rect(x * TILE, y * TILE, TILE, TILE)
            off, on = SHAPES[name]
            image = on if (x, y) in powered else off
            screen.blit(pygame.transform.rotate(image, -90 * turns), rect)

            pygame.draw.rect(screen, 'black', rect, 1) 

        screen.blit(text, (5,575))

        if solved:
            if level < LEVELS:
                message = f"LEVEL {level} complete! Press Enter to continue"
            else:
                message = "All levels complete! Enter to quit"
            prompt = stat_font.render(message, True, 'white', 'black')
            screen.blit(prompt, prompt.get_rect(center=(width // 2, height // 2)))

        ends = [p for p, (name, _) in tiles.items() if name == 'end']
        menu.draw(screen, sum(p in powered for p in ends), len(ends))

        
        pygame.display.update()
        await asyncio.sleep(0)

    pygame.quit()

asyncio.run(main())