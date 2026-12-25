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

one = pygame.transform.scale(one,(100,100))
two = pygame.transform.scale(two,(100,100))
three = pygame.transform.scale(three,(100,100))
four = pygame.transform.scale(four,(100,100))
c = 0
r = 0

row,col = 0,0
# one_rect = one.get_rect(topleft=(r,c))

# TILES,ROWS,COLS = 100,5,5
images = [one,two,three,four]
tiles = []
for x in range(0, width, 100):
    for y in range(0, height, 100):
        image = pygame.transform.rotate(random.choice(images), random.choice([0, 90, 180, 270]))
        tiles.append([image, image.get_rect(topleft=(x,y))])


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
            for tile in tiles:
                if tile[1].collidepoint(event.pos):
                    tile[0] = pygame.transform.rotate(tile[0], -90)

            
    text = stat_font.render(f"Timer: {elapsed_time:.2f}",True,(0,0,0))
    # screen.blit(text, (10,10))

    # GRID
    # c = 0
    # r = 0
    # while r <= width:
    #     while c <= height:
    #         grid = pygame.Rect(r,c,100,100)
    #         pygame.draw.rect(screen,'black',grid,1)
    #         # one_rect = one.get_rect(topleft=(r,c))
    #         screen.blit(one,one_rect)
    #         c += 100
    #     c = 0
    #     r += 100

    # ---TEST---

    for image, rect in tiles:
        screen.blit(image, rect)
        pygame.draw.rect(screen, 'black', rect, 1)

    # pygame.draw.rect(screen,'pink',rect_1)
    # screen.blit(home_page,(0,0))
    pygame.display.update()

pygame.quit()