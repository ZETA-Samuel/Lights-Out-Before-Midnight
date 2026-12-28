import sys
import webbrowser
import pygame

WEB_URL = 'https://zeta-samuel.itch.io/lights-out-before-midnight'
ICONS = ['achievement', 'connected', 'disconnected', 'locked', 'medium_connected', 'music', 'music_off', 'pause', 'play', 'settings', 'web']

class Menu:
    def __init__(self, levels):
        self.levels = levels
        self.icons = {n: pygame.transform.scale(pygame.image.load(f'assets/ui/{n}.png').convert_alpha(), (64,64)) for n in ICONS}
        self.font = pygame.font.Font(None, 30)
        self.open = False
        self.paused = False
        self.page = 'main'     # main, levels, or awards
        self.unlocked = 1
        self.completed = set()
        self.note = ''

        self.music_on = True
        self.sounds = {n: pygame.mixer.Sound(f'music/{n}.ogg') for n in ('button','complete','start')}

        self.panel = pygame.Rect(120,100,560,400)
        names = ['play', 'music', 'levels', 'awards','web']
        self.buttons = {n: pygame.Rect(160 + i * 104, 210, 64, 64) for i, n in enumerate(names)}
        self.level_boxes = {n: pygame.Rect(180 + (n - 1) % 6 * 76, 210 + (n - 1) // 6 * 90, 64, 64) for n in range(1, levels + 1)}

    def sound(self, name):
        self.sounds[name].play()

    def music(self, name):
        pygame.mixer.music.load(f'music/{name}.ogg')
        pygame.mixer.music.play(-1)
        if not self.music_on:
            pygame.mixer.music.pause()

    @property
    def frozen(self):
        return self.open or self.paused

    def complete(self, level):
        self.completed.add(level)
        self.unlocked = max(self.unlocked, min(level + 1, self.levels))

    def handle(self,event):
        """"Returns a level number to load, True if the event was used, or False."""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_TAB:
                self.open = not self.open
                self.page, self.note = 'main',''
                return True

            if event.key == pygame.K_ESCAPE and self.open:
                if self.page == 'main':
                    self.open = False
                self.page = 'main'
                return True

        if not self.frozen or event.type not in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
            return False
        if not self.open or event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
            return True

        if self.page == 'main' and any(r.collidepoint(event.pos) for r in self.buttons.values()):
            self.sound('button')

        if self.page == 'levels':
            for n, box in self.level_boxes.items():
                if box.collidepoint(event.pos) and n <= self.unlocked:
                    self.open = self.paused = False
                    self.sound('button')
                    return n
        elif self.page == 'main':
            clicked = next((n for n, r in self.buttons.items() if r.collidepoint(event.pos)), None)

            if clicked == 'play':    # pause / resume

                self.paused = not self.paused
                if not self.paused:
                    self.open = False
            elif clicked == 'music':
                self.music_on = not self.music_on
                if self.music_on:
                    pygame.mixer.music.unpause()
                else:
                    pygame.mixer.music.pause()

            elif clicked in ('levels', 'awards'):
                self.page = clicked
            elif clicked == 'web':
                if not WEB_URL:
                    self.note = 'Set WEB_URL in ui.py'
                elif sys.platform == 'emscripten':
                    import platform
                    platform.window.open(WEB_URL, '_blank')
                else:
                    webbrowser.open(WEB_URL)
        return True

    def text(self, screen, words, pos, color='black'):
        image = self.font.render(words, True, color)
        screen.blit(image, image.get_rect(center=pos))

    def draw(self, screen, lit_ends, total_ends):
        if not self.open:
            if self.paused:
                self.text(screen, 'Paused - press Tab', (400,30), 'red')
            return

        shade = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        shade.fill((0,0,0,160))
        screen.blit(shade, (0,0))
        pygame.draw.rect(screen, (235,235,235), self.panel, border_radius=12)
        screen.blit(self.icons['settings'], (140,115))
        title = {'main': 'Settings', 'levels': 'Levels', 'awards': 'Achievements'}[self.page]
        self.text(screen, title, (400,147))

        if self.page == 'main':
            icons = {'play': 'play' if self.paused else 'pause','music': 'music' if self.music_on else 'music_off', 'levels':'locked', 'awards': 'achievement', 'web':'web'}
            labels = {'play': 'Resume' if self.paused else 'Pause', 'music': 'Music', 'levels': 'Levels','awards':'Awards','web':'Website'}
            for name, rect in self.buttons.items():
                screen.blit(self.icons[icons[name]], rect)
                self.text(screen, labels[name], (rect.centerx, rect.bottom + 18))

            if lit_ends == 0:
                status = 'disconnected'
            elif lit_ends < total_ends:
                status = 'medium_connected'
            else:
                status = 'connected'
            screen.blit(self.icons[status], (260, 350))
            self.text(screen, self.note or 'Tab or Esc to close', (400, 465))

        elif self.page == 'levels':
            for n, box in self.level_boxes.items():
                if n <= self.unlocked:
                    pygame.draw.rect(screen, 'white', box, border_radius=8)
                    pygame.draw.rect(screen, 'black', box, 2, border_radius = 8)
                    self.text(screen, str(n), box.center)
                else:
                    screen.blit(self.icons['locked'], box)
            self.text(screen, 'Esc to go back', (400, 465))

        else:
            done = len(self.completed)
            awards = [('First Light: solve a level', done >= 1),('Halfway There: solve 6 levels', done >= 6), ('Midnight Saved: solve every level', done >= self.levels)]

            for i, (words, earned) in enumerate(awards):
                y = 215 + i * 75
                screen.blit(self.icons['achievement' if earned else 'locked'], (160, y - 32))
                self.text(screen, words, (440, y))
            self.text(screen, 'Esc to go back', (400, 465))

            