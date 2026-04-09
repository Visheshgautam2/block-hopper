import pygame
import sys
import random
import math

# ----- Constants -----
WIDTH, HEIGHT = 400, 600
FPS = 60
GRAVITY = 0.5

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
YELLOW = (255, 255, 0)
RED = (255, 0, 0)

# ----- Initialize Pygame -----
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Block Hopper")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 36)

# ----- Classes -----
class Player(pygame.sprite.Sprite):
    def __init__(self, shape='square'):
        super().__init__()
        self.shape = shape
        self.image = pygame.Surface((40, 40), pygame.SRCALPHA)
        # draw chosen shape onto the surface
        if self.shape == 'circle':
            pygame.draw.circle(self.image, GREEN, (20, 20), 20)
        elif self.shape == 'triangle':
            pygame.draw.polygon(self.image, GREEN, [(20, 0), (0, 40), (40, 40)])
        else:
            pygame.draw.rect(self.image, GREEN, (0, 0, 40, 40))
        self.rect = self.image.get_rect()
        self.rect.center = (WIDTH//2, HEIGHT - 100)
        self.vel_y = 0
        self.on_platform = False
        self.charge_time = 0
        self.jump_charging = False

    def update(self, platforms):
        keys = pygame.key.get_pressed()

        # ---- Horizontal Movement ----
        if keys[pygame.K_LEFT]:
            self.rect.x -= 5
        if keys[pygame.K_RIGHT]:
            self.rect.x += 5

        # Keep inside screen
        if self.rect.left < 0:

            self.rect.left = 0
        if self.rect.right > WIDTH:
            self.rect.right = WIDTH

        # ---- Jump Charging ----
        if keys[pygame.K_SPACE] and self.on_platform:
            self.jump_charging = True
            self.charge_time += 1 / FPS
        elif self.jump_charging:
            self.jump()
            self.jump_charging = False
            self.charge_time = 0

        # ---- Gravity ----
        self.vel_y += GRAVITY
        self.rect.y += self.vel_y

        # ---- Platform Collision ----
        self.on_platform = False
        for plat in platforms:
            if self.rect.colliderect(plat.rect) and self.vel_y >= 0:
                if self.rect.bottom <= plat.rect.bottom + 10:
                    self.rect.bottom = plat.rect.top
                    self.vel_y = 0
                    self.on_platform = True
                    
                    # Handle Booster platform: instant strong jump
                    if plat.platform_type == Platform.BOOSTER:
                        self.vel_y = -25  # Strong instant jump
                    # Handle Normal and Weak platforms: charge mechanism
                    elif plat.platform_type in [Platform.NORMAL, Platform.WEAK]:
                        if self.charge_time > plat.max_hold_time:
                            plat.break_platform()
                    # Countdown platforms don't break from charging
                    
                    # If the platform is moving, carry the player along horizontally
                    if getattr(plat, 'moving', False):
                        self.rect.x += plat.speed

    def jump(self):
        jump_power = min(15, self.charge_time * 10)  # Adjust factor for feel
        self.vel_y = -jump_power

    def draw_charge_bar(self, surface):
        if self.jump_charging:
            bar_width = 40
            bar_height = 5
            fill = min(1.0, self.charge_time / 1.5)  # Max charge = 1.5s
            color = GREEN if fill < 0.6 else YELLOW if fill < 1 else RED
            pygame.draw.rect(surface, color, 
                             (self.rect.left, self.rect.top - 10, bar_width * fill, bar_height))
            pygame.draw.rect(surface, WHITE, 
                             (self.rect.left, self.rect.top - 10, bar_width, bar_height), 1)


class Platform(pygame.sprite.Sprite):
    # Platform types
    NORMAL = 'normal'
    WEAK = 'weak'
    COUNTDOWN = 'countdown'
    BOOSTER = 'booster'

    def __init__(self, x, y, width=100, height=20, max_hold_time=1.2, moving=False, speed=0, platform_type='normal'):
        super().__init__()
        self.width = width
        self.height = height
        self.platform_type = platform_type
        self.image = pygame.Surface((width, height), pygame.SRCALPHA)
        self.rect = self.image.get_rect(topleft=(x, y))
        self.max_hold_time = max_hold_time
        self.broken = False
        self.moving = moving
        self.speed = speed
        self.countdown_time = 3.0 if platform_type == self.COUNTDOWN else 0
        self.recalculate_image()

    def recalculate_image(self):
        """Redraw platform based on type and state"""
        self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        
        if self.broken:
            # Broken platform (red)
            pygame.draw.rect(self.image, RED, (0, 0, self.width, self.height))
            pygame.draw.line(self.image, (200, 0, 0), (0, self.height//2), (self.width, self.height//2), 2)
        elif self.platform_type == self.NORMAL:
            # Normal platform (white/green base)
            pygame.draw.rect(self.image, WHITE, (0, 0, self.width, self.height))
            pygame.draw.rect(self.image, GREEN, (2, 2, self.width - 4, self.height - 4))
        elif self.platform_type == self.WEAK:
            # Weak platform (yellow with crack)
            pygame.draw.rect(self.image, YELLOW, (0, 0, self.width, self.height))
            pygame.draw.line(self.image, (200, 150, 0), (self.width//3, 0), (self.width//3, self.height), 2)
            pygame.draw.line(self.image, (200, 150, 0), (2*self.width//3, 0), (2*self.width//3, self.height), 2)
        elif self.platform_type == self.COUNTDOWN:
            # Countdown platform (red with timer display)
            pygame.draw.rect(self.image, RED, (0, 0, self.width, self.height))
            pygame.draw.rect(self.image, (150, 0, 0), (2, 2, self.width - 4, self.height - 4))
            # Draw timer number
            if self.countdown_time > 0:
                timer_text = font.render(f"{int(self.countdown_time) + 1}", True, WHITE)
                self.image.blit(timer_text, (self.width//2 - timer_text.get_width()//2, 
                                             self.height//2 - timer_text.get_height()//2))
        elif self.platform_type == self.BOOSTER:
            # Booster platform (blue with arrow)
            booster_color = (100, 150, 255)  # Light blue
            pygame.draw.rect(self.image, booster_color, (0, 0, self.width, self.height))
            pygame.draw.rect(self.image, (50, 100, 200), (2, 2, self.width - 4, self.height - 4))
            # Draw up arrow
            arrow_x = self.width // 2
            arrow_y = self.height // 2
            pygame.draw.polygon(self.image, WHITE, 
                               [(arrow_x, arrow_y - 5), (arrow_x - 4, arrow_y + 2), (arrow_x + 4, arrow_y + 2)])
        
        # Add movement direction indicators for moving platforms
        if self.moving and not self.broken:
            # Draw movement arrows on the sides
            if self.speed > 0:
                # Arrow pointing right
                pygame.draw.polygon(self.image, WHITE, [(self.width - 6, 5), (self.width - 6, self.height - 5), (self.width - 2, self.height//2)])
            elif self.speed < 0:
                # Arrow pointing left
                pygame.draw.polygon(self.image, WHITE, [(2, 5), (2, self.height - 5), (6, self.height//2)])

    def break_platform(self):
        self.broken = True
        self.recalculate_image()

    def update(self):
        if self.moving:
            self.rect.x += self.speed
            if self.rect.left <= 0 or self.rect.right >= WIDTH:
                self.speed = -self.speed
        
        # Update countdown timer for countdown platforms
        if self.platform_type == self.COUNTDOWN and not self.broken:
            self.countdown_time -= 1 / FPS
            if self.countdown_time <= 0:
                self.broken = True
            self.recalculate_image()

# ----- Helper Functions -----
def draw_score(surface, score):
    score_text = font.render(f"Score: {score}", True, WHITE)
    surface.blit(score_text, (10, 10))

def get_platform_type(score):
    """Get random platform type based on difficulty (score)"""
    if score < 50:  # Early game
        probabilities = [0.70, 0.15, 0.10, 0.05]  # Normal, Weak, Countdown, Booster
    elif score < 150:  # Mid game
        probabilities = [0.50, 0.25, 0.15, 0.10]
    else:  # Late game
        probabilities = [0.35, 0.30, 0.25, 0.10]
    
    rand = random.random()
    types = [Platform.NORMAL, Platform.WEAK, Platform.COUNTDOWN, Platform.BOOSTER]
    cumulative = 0
    for prob, ptype in zip(probabilities, types):
        cumulative += prob
        if rand < cumulative:
            return ptype
    return Platform.NORMAL

def spawn_platform(min_y, score):
    """Spawn a new platform with type and properties based on difficulty"""
    difficulty = score
    base_width = max(40, 110 - difficulty // 3)
    base_max_hold = max(0.4, 1.2 - difficulty * 0.01)
    # Increase moving platform probability with difficulty: 15% -> 50%
    move_prob = 0.15 + (difficulty / 300)  # Scales from 15% to 50% as score increases
    move_prob = min(0.50, move_prob)
    
    width = random.randint(max(40, base_width - 20), base_width)
    x = random.randint(0, WIDTH - width)
    y = min_y - random.randint(60, 110 - int(difficulty/10))
    max_hold = random.uniform(max(0.4, base_max_hold - 0.2), base_max_hold + 0.2)
    moving = random.random() < move_prob
    
    # Vary speed based on difficulty: faster platforms as game gets harder
    if moving:
        base_speed = 1.5 + (difficulty / 100)  # Speed increases with difficulty
        speed_magnitude = random.choice([1, 2, 3]) + random.uniform(0, difficulty / 150)
        speed = speed_magnitude * (1 if random.random() < 0.5 else -1)
    else:
        speed = 0
    
    platform_type = get_platform_type(score)
    
    plat = Platform(x, y, width=width, max_hold_time=max_hold, moving=moving, speed=speed, platform_type=platform_type)
    return plat

def choose_shape():
    prompt = True
    selection = 'square'
    while prompt:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1:
                    selection = 'square'
                    prompt = False
                elif event.key == pygame.K_2:
                    selection = 'circle'
                    prompt = False
                elif event.key == pygame.K_3:
                    selection = 'triangle'
                    prompt = False
        screen.fill(BLACK)
        # Instruction
        txt = font.render('Choose your shape: 1  2  3', True, WHITE)
        screen.blit(txt, (WIDTH//2 - txt.get_width()//2, 40))

        # positions for previews
        y_center = HEIGHT//2
        x1 = WIDTH//4
        x2 = WIDTH//2
        x3 = 3*WIDTH//4

        # Draw square preview
        sq_rect = pygame.Rect(0, 0, 60, 60)
        sq_rect.center = (x1, y_center)
        pygame.draw.rect(screen, GREEN, sq_rect)
        num1 = font.render('1', True, WHITE)
        screen.blit(num1, (sq_rect.centerx - num1.get_width()//2, sq_rect.bottom + 8))

        # Draw circle preview
        pygame.draw.circle(screen, GREEN, (x2, y_center), 30)
        num2 = font.render('2', True, WHITE)
        screen.blit(num2, (x2 - num2.get_width()//2, y_center + 38))

        # Draw triangle preview
        tri_points = [(x3, y_center - 30), (x3 - 30, y_center + 30), (x3 + 30, y_center + 30)]
        pygame.draw.polygon(screen, GREEN, tri_points)
        num3 = font.render('3', True, WHITE)
        screen.blit(num3, (x3 - num3.get_width()//2, y_center + 38))
        pygame.display.flip()
        clock.tick(FPS)
    return selection

def init_game(shape):
    """Initialize game state with chosen player shape"""
    player = Player(shape)
    platforms = pygame.sprite.Group()
    # Initial platforms (spread downward) - all Normal type for early game
    for i in range(7):
        width = random.randint(80, 110)
        x = random.randint(0, WIDTH - width)
        y = HEIGHT - i * 100
        max_hold = random.uniform(0.9, 1.4)
        plat = Platform(x, y, width=width, max_hold_time=max_hold, platform_type=Platform.NORMAL)
        platforms.add(plat)
    return player, platforms

# ----- Game Setup -----
chosen_shape = choose_shape()
player, platforms = init_game(chosen_shape)
camera_offset = 0
score = 0

# ----- Main Loop -----
running = True
while running:
    clock.tick(FPS)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

    # Update
    player.update(platforms)

    # Remove broken platforms and platforms too far below
    for plat in list(platforms):
        if plat.broken:
            platforms.remove(plat)
        elif plat.rect.y > HEIGHT + 100:  # Remove platforms far below visible area
            platforms.remove(plat)

    # Update moving platforms
    for plat in platforms:
        plat.update()

    # Move camera if player is high
    if player.rect.top < HEIGHT//3:
        shift = HEIGHT//3 - player.rect.top
        player.rect.top = HEIGHT//3
        camera_offset += shift
        score = camera_offset // 10  # Convert offset to score
        for plat in platforms:
            plat.rect.y += shift
    
    # Continuously generate new platforms as player climbs with difficulty scaling
    # Spawn platforms ahead of the player's highest position
    min_platform_y = min(plat.rect.y for plat in platforms) if platforms else 0
    while min_platform_y > -400:  # Maintain platforms well ahead
        plat = spawn_platform(min_platform_y, score)
        platforms.add(plat)
        min_platform_y = plat.rect.y
    
    # Restart game when player falls
    if player.rect.top > HEIGHT:
        player, platforms = init_game(chosen_shape)
        camera_offset = 0
        score = 0

    # Draw
    screen.fill(BLACK)
    platforms.draw(screen)
    screen.blit(player.image, player.rect)
    player.draw_charge_bar(screen)
    draw_score(screen, score)

    pygame.display.flip()
