import pygame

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

running = True
while running:
    dt = clock.tick(60)/1000
    current_time = pygame.time.get_ticks()
    elapsed_time = (current_time - start_time)/1000
    screen.fill(bg)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    text = stat_font.render(f"Timer: {elapsed_time:.2f}",True,(0,0,0))
    screen.blit(text, (10,10))

    pygame.draw.rect(screen,'pink',rect_1)
    screen.blit(home_page,(0,0))
    pygame.display.update()

pygame.quit()