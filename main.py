import pygame
import random

pygame.init()


width, height = 800, 600

screen = pygame.display.set_mode((width,height))
pygame.display.set_caption('Lights Out B4 Mid-Night')
start_time = pygame.time.get_ticks()
clock = pygame.time.Clock()

# bg color
bg = 'white'

# rects
rect_1 = pygame.Rect((width/2)-30,(height/2)-15,60,30)

# fonts
stat_font = pygame.font.SysFont('comic sans', 20)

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

# name : (unpowered image, powered image, open sides)

SHAPES = {
    'corner': (one, three, [RIGHT,DOWN]),
    'straight': (two, four, (UP, DOWN)), 
}

SOURCE = (0,0)
SOURCE_SIDES = {RIGHT}

# (col, row): [shape name, quarter turns]
tiles = {(x,y): [random.choice(list(SHAPES)), random.randrange(4)] for x in range(COLS) for y in range(ROWS)}

def open_sides(pos):
    if pos == SOURCE:
        return SOURCE_SIDES

    name, turns = tiles[pos]
    return {(side + turns) % 4 for side in SHAPES[name][2]}

def find_powered():
    powered, todo = {SOURCE},[SOURCE]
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

running = True
while running:
    dt = clock.tick(60)/1000
    current_time = pygame.time.get_ticks()
    elapsed_time = (current_time - start_time)/1000
    screen.fill(bg)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN:
            pos = (event.pos[0] // TILE, event.pos[1] // TILE)
            if pos in tiles and pos != SOURCE:
                tiles[pos][1] = (tiles[pos][1] + 1) % 4

            
    text = stat_font.render(f"Timer: {elapsed_time:.2f}",True,(0,0,0))

    

    powered = find_powered()
    for (x,y), (name,turns) in tiles.items():
        rect = pygame.Rect(x * TILE, y * TILE, TILE, TILE)
        if (x,y) == SOURCE:
            screen.blit(seven, rect)
        else:
            off, on, _ = SHAPES[name]
            image = on if  (x,y) in powered else off
            screen.blit(pygame.transform.rotate(image, -90 * turns), rect)
        pygame.draw.rect(screen, 'black', rect, 1) 
        for side in open_sides((x,y)):
            dx,dy = STEPS[side]
            # pygame.draw.line(screen, 'red', rect.center, (rect.centerx + dx * 50, rect.centery + dy * 50), 4)

    pygame.display.update()

pygame.quit()