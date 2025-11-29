import pygame
import random
import math
import sys

# -------------------------------
# Initialization
# -------------------------------
pygame.init()
info = pygame.display.Info()
WIDTH, HEIGHT = info.current_w, info.current_h  # Fullscreen
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN)
pygame.display.set_caption("Neon Cyber Dragon Shooter")

clock = pygame.time.Clock()
font = pygame.font.SysFont("comicsansms", 36, bold=True)
font_small = pygame.font.SysFont("comicsansms", 24, bold=True)

# -------------------------------
# Colors
# -------------------------------
BG_TOP = (10, 10, 40)
BG_BOTTOM = (0, 0, 10)
DRAGON_COLOR = (0, 255, 255)
BULLET_COLORS = [(255,0,0),(255,127,0),(255,255,0),(0,255,0),(0,0,255),(139,0,255)]
ENEMY_COLOR = (255,0,255)
BOSS_COLOR = (255, 0, 120)
POWERUP_COLOR = (0,255,0)
COIN_COLOR = (255,215,0)
HEALTH_COLOR = (0,255,0)
SHIELD_COLOR = (0,255,255,50)
LASER_COLOR = (255,0,255)

# -------------------------------
# Sounds
# -------------------------------
shoot_sound = pygame.mixer.Sound(pygame.mixer.Sound(pygame.mixer.Sound(buffer=b'\x00'*1000)))
explosion_sound = pygame.mixer.Sound(pygame.mixer.Sound(pygame.mixer.Sound(buffer=b'\x00'*1000)))
coin_sound = pygame.mixer.Sound(pygame.mixer.Sound(pygame.mixer.Sound(buffer=b'\x00'*1000)))
powerup_sound = pygame.mixer.Sound(pygame.mixer.Sound(pygame.mixer.Sound(buffer=b'\x00'*1000)))

# -------------------------------
# Game Variables
# -------------------------------
player_width = 80
player_height = 40
player_x = WIDTH//2
player_y = HEIGHT - 150
player_speed = 12
player_health = 100

bullets = []
enemies = []
bosses = []
powerups = []
coins = []
particles = []

score = 0
game_over = False
shoot_cooldown = 0
powerup_active = None
powerup_timer = 0

# -------------------------------
# Background stars for animation
# -------------------------------
stars = [[random.randint(0, WIDTH), random.randint(0, HEIGHT), random.randint(1,3)] for _ in range(200)]

# -------------------------------
# Helper Functions
# -------------------------------
def draw_gradient():
    for y in range(HEIGHT):
        t = y / HEIGHT
        r = BG_TOP[0]*(1-t)+BG_BOTTOM[0]*t
        g = BG_TOP[1]*(1-t)+BG_BOTTOM[1]*t
        b = BG_TOP[2]*(1-t)+BG_BOTTOM[2]*t
        pygame.draw.line(screen, (int(r),int(g),int(b)), (0,y), (WIDTH,y))

def draw_stars():
    for s in stars:
        x,y,size = s
        pygame.draw.circle(screen,(255,255,255), (x,y), size)
        s[1]+=size
        if s[1]>HEIGHT:
            s[0]=random.randint(0,WIDTH)
            s[1]=0
            s[2]=random.randint(1,3)

def draw_player(x, y):
    # Dragon body
    pygame.draw.polygon(screen, DRAGON_COLOR, [(x,y),(x-40,y+40),(x+40,y+40)])
    # Shield aura
    if powerup_active=="shield":
        pygame.draw.circle(screen, SHIELD_COLOR[:3], (int(x),int(y+20)), 60,3)

def spawn_enemy():
    x = random.randint(50, WIDTH-50)
    enemies.append([x, -60, random.randint(2,5), 50])  # x, y, speed, health

def spawn_boss():
    x = WIDTH//2
    bosses.append([x, -100, 2, 200])  # x, y, speed, health

def spawn_powerup():
    x = random.randint(50, WIDTH-50)
    y = -50
    kind = random.choice(["rapid","shield","bomb","laser"])
    powerups.append([x, y, 3, kind])

def spawn_coin():
    x = random.randint(50, WIDTH-50)
    y = -50
    coins.append([x, y, 3])

def draw_enemy(e):
    x,y,_,_ = e
    pygame.draw.rect(screen, ENEMY_COLOR, (x-25, y-25, 50,50), border_radius=10)

def draw_boss(b):
    x,y,_,bhealth = b
    pygame.draw.rect(screen, BOSS_COLOR, (x-50, y-50, 100,100), border_radius=15)
    pygame.draw.rect(screen, (255,0,0), (x-50, y-60, 100, 8))
    pygame.draw.rect(screen, (0,255,0), (x-50, y-60, 100*bhealth/200,8))

def draw_bullets():
    for i,b in enumerate(bullets):
        x,y,color_idx = b
        pygame.draw.circle(screen, BULLET_COLORS[color_idx%len(BULLET_COLORS)], (int(x),int(y)), 8)
        pygame.draw.line(screen, BULLET_COLORS[(color_idx+1)%len(BULLET_COLORS)], (x,y+8),(x,y+15),2)

def draw_powerups():
    for p in powerups:
        x,y,_,kind = p
        pygame.draw.circle(screen, POWERUP_COLOR, (int(x),int(y)), 20)
        pygame.draw.circle(screen, (0,0,0), (int(x),int(y)), 20,2)
        text = font_small.render(kind[0].upper(), True, (0,0,0))
        screen.blit(text, (x-7,y-10))

def draw_coins():
    for c in coins:
        x,y,_ = c
        pygame.draw.circle(screen, COIN_COLOR, (int(x),int(y)), 10)

def draw_particles():
    for p in particles:
        x,y,vx,vy,life,color = p
        pygame.draw.circle(screen, color, (int(x),int(y)), max(1, life//2))
        p[0]+=vx
        p[1]+=vy
        p[4]-=1
    particles[:] = [p for p in particles if p[4]>0]

def create_particles(x,y,color,amount=15):
    for _ in range(amount):
        particles.append([x,y,random.uniform(-4,4),random.uniform(-4,4),random.randint(10,20),color])

def draw_health_bar():
    pygame.draw.rect(screen,(255,0,0),(20,HEIGHT-40,200,20))
    pygame.draw.rect(screen,HEALTH_COLOR,(20,HEIGHT-40,200*player_health/100,20))

def draw_score():
    score_text = font.render(f"Score: {score}",True,(255,255,255))
    screen.blit(score_text,(WIDTH-200, HEIGHT-40))

# -------------------------------
# Main Menu
# -------------------------------
def main_menu():
    while True:
        screen.fill((0,0,0))
        draw_gradient()
        draw_stars()
        title = font.render("NEON CYBER DRAGON SHOOTER", True, (0,255,255))
        play_text = font.render("Press ENTER to Play", True, (255,255,0))
        quit_text = font.render("Press ESC to Quit", True, (255,0,0))
        screen.blit(title, (WIDTH//2-400, HEIGHT//3))
        screen.blit(play_text, (WIDTH//2-180, HEIGHT//2))
        screen.blit(quit_text, (WIDTH//2-150, HEIGHT//2+60))
        pygame.display.update()

        for event in pygame.event.get():
            if event.type==pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type==pygame.KEYDOWN:
                if event.key==pygame.K_RETURN: return
                if event.key==pygame.K_ESCAPE: pygame.quit(); sys.exit()

# -------------------------------
# Game Loop
# -------------------------------
def game_loop():
    global player_x, player_y, player_health, bullets, enemies, bosses, powerups, coins, particles
    global score, shoot_cooldown, powerup_active, powerup_timer

    spawn_boss_timer = 0

    while True:
        clock.tick(60)
        draw_gradient()
        draw_stars()

        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and player_x>50: player_x-=player_speed
        if keys[pygame.K_RIGHT] and player_x<WIDTH-50: player_x+=player_speed
        if keys[pygame.K_UP] and player_y>50: player_y-=player_speed
        if keys[pygame.K_DOWN] and player_y<HEIGHT-50: player_y+=player_speed

        # Shooting
        if keys[pygame.K_SPACE] and shoot_cooldown==0:
            bullets.append([player_x, player_y-40, score%len(BULLET_COLORS)])
            shoot_cooldown = 8
            shoot_sound.play()
        if shoot_cooldown>0: shoot_cooldown-=1

        # Spawn enemies/powerups/coins/boss
        if random.random()<0.02: spawn_enemy()
        if random.random()<0.001: spawn_powerup()
        if random.random()<0.003: spawn_coin()
        spawn_boss_timer+=1
        if spawn_boss_timer>1800: spawn_boss(); spawn_boss_timer=0

        # Move entities
        for e in enemies: e[1]+=e[2]
        enemies[:] = [e for e in enemies if e[1]<HEIGHT+50]

        for b in bosses: b[1]+=b[2]
        bosses[:] = [b for b in bosses if b[1]<HEIGHT+200]

        for p in powerups: p[1]+=p[2]
        powerups[:] = [p for p in powerups if p[1]<HEIGHT+50]

        for c in coins: c[1]+=c[2]
        coins[:] = [c for c in coins if c[1]<HEIGHT+50]

        for b in bullets: b[1]-=15
        bullets[:] = [b for b in bullets if b[1]>-20]

        # Collisions bullets-enemies
        for e in enemies[:]:
            ex,ey,_,health = e
            for b in bullets[:]:
                bx,by,_ = b
                if math.hypot(ex-bx,ey-by)<40:
                    health-=50
                    bullets.remove(b)
                    if health<=0:
                        create_particles(ex,ey,(255,0,255))
                        explosion_sound.play()
                        score+=10
                        enemies.remove(e)
                    else:
                        e[3]=health

        # Collisions bullets-boss
        for bss in bosses[:]:
            bx,by,_,bhealth = bss
            for bl in bullets[:]:
                bx2,by2,_ = bl
                if math.hypot(bx-bx2,by-by2)<70:
                    bhealth-=20
                    bullets.remove(bl)
                    if bhealth<=0:
                        create_particles(bx,by,(255,50,50),50)
                        explosion_sound.play()
                        score+=50
                        bosses.remove(bss)
                    else:
                        bss[3]=bhealth

        # Collisions player-enemies
        for e in enemies:
            if math.hypot(player_x-e[0],player_y-e[1])<60:
                if powerup_active!="shield": player_health-=1
                create_particles(player_x,player_y,(0,255,255),5)

        for bss in bosses:
            if math.hypot(player_x-bss[0],player_y-bss[1])<100:
                if powerup_active!="shield": player_health-=2
                create_particles(player_x,player_y,(0,255,255),8)

        # Collisions player-powerup
        for p in powerups[:]:
            if math.hypot(player_x-p[0],player_y-p[1])<40:
                powerup_active = p[3]
                powerup_timer = 600
                powerups.remove(p)
                powerup_sound.play()

        # Collisions player-coins
        for c in coins[:]:
            if math.hypot(player_x-c[0],player_y-c[1])<40:
                score+=5
                coins.remove(c)
                coin_sound.play()

        # Powerup timer
        if powerup_active:
            powerup_timer-=1
            if powerup_timer<=0:
                powerup_active=None

        # Draw all elements
        draw_player(player_x,player_y)
        for e in enemies: draw_enemy(e)
        for bss in bosses: draw_boss(bss)
        draw_bullets()
        draw_powerups()
        draw_coins()
        draw_particles()
        draw_health_bar()
        draw_score()

        pygame.display.update()

        # Game Over
        if player_health<=0:
            game_over_text = font.render("GAME OVER!", True, (255,50,50))
            screen.blit(game_over_text,(WIDTH//2-150, HEIGHT//2))
            pygame.display.update()
            pygame.time.delay(3000)
            pygame.quit()
            sys.exit()

        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and event.key==pygame.K_ESCAPE:
                pygame.quit()
                sys.exit()

# -------------------------------
# Run Game
# -------------------------------
main_menu()
game_loop()
