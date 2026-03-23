import pygame
import random
import os

# --- AYARLAR VE RENKLER ---
pygame.init()
try: pygame.mixer.init()
except: pass

# Nostaljik Ördek Ailesi & Havuz Renk Paleti (image_3.png)
COLOR_BG = (100, 149, 237)      # Havuz Mavisi (Zemin)
COLOR_DUCKBODY = (255, 255, 0)  # Parlak Sarı (Gövde)
COLOR_EYE = (0, 0, 0)          
COLOR_BEAK = (255, 140, 0)     # Turuncu Gaga
COLOR_BOW = (255, 105, 180)    # Pembe Kurdele (Kafada)
COLOR_TEXT = (255, 255, 255)   # Beyaz Yazı
COLOR_HIGHLIGHT = (255, 69, 0) # Ekmek (Yem) - Turuncu/Kırmızı
COLOR_NEST = (160, 82, 45)     # Kahverengi Yuva
COLOR_GRASS = (34, 139, 34)    # Çim Rengi (Havuz Kenarı)
COLOR_SHINE = (240, 248, 255)  # Su Parıltısı (Beyazımsı)

WIDTH, HEIGHT = 600, 400
BLOCK_SIZE = 20
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption('Duck AI: Future Talent Edition')
clock = pygame.time.Clock()

# --- FONT AYARLARI (İTALİK) ---
font_small = pygame.font.SysFont("courier", 18, bold=True, italic=True)
font_large = pygame.font.SysFont("courier", 30, bold=True, italic=True)

# --- REKOR KAYIT SİSTEMİ ---
def get_high_score():
    if not os.path.exists("rekor.txt"): return 0, "Anonim"
    with open("rekor.txt", "r") as f:
        content = f.read().split(",")
        try: return int(content[0]), content[1]
        except: return 0, "Anonim"

def save_high_score(score, name):
    high_score, _ = get_high_score()
    if score > high_score:
        with open("rekor.txt", "w") as f: f.write(f"{score},{name}")

# --- ARKA PLAN ÇİZİMİ (Havuz, Yuva, Parıltılar) ---
def draw_background():
    """Havuzun dışını çim, içini parıltılı su olarak çizer."""
    pool_rect = pygame.Rect(WIDTH // 4, HEIGHT // 4, WIDTH // 2, HEIGHT // 2)
    water_rect = pool_rect.inflate(-20, -20)
    nest_rect = pygame.Rect(5, 5, BLOCK_SIZE * 3, BLOCK_SIZE * 3)

    # 1. Çim ve Su Alanlarını Çiz (Nostaljik grid)
    for y in range(0, HEIGHT, BLOCK_SIZE // 2):
        for x in range(0, WIDTH, BLOCK_SIZE // 2):
            rect = pygame.Rect(x, y, BLOCK_SIZE // 2, BLOCK_SIZE // 2)
            if water_rect.colliderect(rect):
                # Su Alanı
                pygame.draw.rect(screen, (70, 130, 180), rect)
                # --- SU PARILTILARI ---
                if random.random() > 0.98: # %2 ihtimalle parıltı ekle
                    pygame.draw.rect(screen, COLOR_SHINE, [x+2, y+2, 4, 4])
            else:
                # Havuz Dışı Çim Alanı
                color = (50, 205, 50) if (x // 10 + y // 10) % 2 == 0 else COLOR_GRASS
                pygame.draw.rect(screen, color, rect)

    # 2. Havuz Kenarı (Tiled Çerçevenin Dışı - image_3.png)
    pygame.draw.rect(screen, (34, 139, 34), pool_rect, 4, border_radius=5)

    # 3. Yuva (Sol Üst)
    pygame.draw.rect(screen, COLOR_NEST, nest_rect, border_radius=10)
    # Yuvanın İçine Saman detayları
    for i in range(2):
        pygame.draw.line(screen, (210, 180, 140), (10, 15+i*10), (50, 15+i*10), 2)

# --- GİRİŞ EKRANI (duck_logo.png ile) ---
def input_name():
    logo_loaded = False
    try:
        # LOGO ADI DUCK_LOGO OLARAK GÜNCELLENDİ (image_3.png'deki gibi)
        duck_logo = pygame.image.load("duck_logo.png")
        duck_logo = pygame.transform.scale(duck_logo, (150, 150))
        logo_loaded = True
    except:
        logo_loaded = False

    name = ""
    input_active = True
    while input_active:
        screen.fill((100, 149, 237)) 
        if logo_loaded:
            screen.blit(duck_logo, (WIDTH // 2 - 75, HEIGHT // 8))
            text_y = HEIGHT // 2
        else:
            text_y = HEIGHT // 3

        txt = font_large.render("ÖRDEK ADINI YAZIN:", True, COLOR_TEXT)
        name_display = font_large.render(name + "_", True, (255, 255, 0))
        
        screen.blit(txt, [WIDTH//6, text_y])
        screen.blit(name_display, [WIDTH//4, text_y + 50])
        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); quit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN and name != "": input_active = False
                elif event.key == pygame.K_BACKSPACE: name = name[:-1]
                else: 
                    if len(name) < 10 and event.unicode.isalnum(): name += event.unicode
    return name

# --- MÜZİK ---
try:
    pygame.mixer.music.load("intro_music.mp3")
    pygame.mixer.music.play(-1)
except: 
    pass

def draw_ducks(snake_list, dx, dy):
    """Anne ördek ve BİREBİR AYNI görünen yavruları çizer."""
    for i, pos in enumerate(snake_list):
        # Gövde (Smooth Kare)
        pygame.draw.rect(screen, COLOR_DUCKBODY, [pos[0]+1, pos[1]+1, BLOCK_SIZE-2, BLOCK_SIZE-2], border_radius=10)
        
        # Detaylar (Anne ve Yavru Aynı)
        if dx >= 0: # Sağ/Dur
            e1, e2 = (pos[0]+14, pos[1]+6), (pos[0]+14, pos[1]+14)
            b_rect = [pos[0]+16, pos[1]+6, 6, 8]
        elif dx < 0: # Sol
            e1, e2 = (pos[0]+6, pos[1]+6), (pos[0]+6, pos[1]+14)
            b_rect = [pos[0]-2, pos[1]+6, 6, 8]
        elif dy < 0: # Yukarı
            e1, e2 = (pos[0]+6, pos[1]+6), (pos[0]+14, pos[1]+6)
            b_rect = [pos[0]+6, pos[1]-2, 8, 6]
        else: # Aşağı
            e1, e2 = (pos[0]+6, pos[1]+14), (pos[0]+14, pos[1]+14)
            b_rect = [pos[0]+6, pos[1]+16, 8, 6]

        pygame.draw.circle(screen, COLOR_EYE, e1, 2)
        pygame.draw.circle(screen, COLOR_EYE, e2, 2)
        pygame.draw.rect(screen, COLOR_BEAK, b_rect)
        pygame.draw.circle(screen, COLOR_BOW, (pos[0]+10, pos[1]+2), 4)

def game_loop(user_name):
    high_score, high_name = get_high_score()
    game_over, game_close = False, False
    x, y, dx, dy = WIDTH // 2, HEIGHT // 2, 0, 0
    snake_list, snake_length, speed = [], 1, 15
    fx = round(random.randrange(0, WIDTH - BLOCK_SIZE) / 20.0) * 20.0
    fy = round(random.randrange(0, HEIGHT - BLOCK_SIZE) / 20.0) * 20.0
    ai_mode = False # Başlangıçta manuel

    while not game_over:
        while game_close:
            screen.fill((100, 149, 237))
            save_high_score(snake_length - 1, user_name)
            msg = font_large.render("VAKVAKLAR KAYBOLDU!", True, COLOR_TEXT)
            info = font_small.render(f"{user_name}: {snake_length-1} | REKOR ({high_name}): {high_score}", True, (255, 255, 0))
            retry = font_small.render("C: TEKRAR TOPLA  Q: ELVEDA", True, COLOR_TEXT)
            screen.blit(msg, [WIDTH//10, HEIGHT//3])
            screen.blit(info, [WIDTH//7, HEIGHT//2])
            screen.blit(retry, [WIDTH//4, HEIGHT//1.6])
            pygame.display.update()
            for event in pygame.event.get():
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_q: game_over, game_close = True, False
                    if event.key == pygame.K_c: game_loop(user_name)

        for event in pygame.event.get():
            if event.type == pygame.QUIT: game_over = True
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_a: ai_mode = not ai_mode # A tuşu AI aç/kapat
                if not ai_mode:
                    if event.key == pygame.K_LEFT and dx == 0: dx, dy = -BLOCK_SIZE, 0
                    elif event.key == pygame.K_RIGHT and dx == 0: dx, dy = BLOCK_SIZE, 0
                    elif event.key == pygame.K_UP and dy == 0: dy, dx = -BLOCK_SIZE, 0
                    elif event.key == pygame.K_DOWN and dy == 0: dy, dx = BLOCK_SIZE, 0

        # --- YAPAY ZEKA MANTIĞI (Pathfinding - image_3.png) ---
        if ai_mode:
            if x < fx: dx, dy = BLOCK_SIZE, 0
            elif x > fx: dx, dy = -BLOCK_SIZE, 0
            elif y < fy: dy, dx = BLOCK_SIZE, 0
            elif y > fy: dy, dx = -BLOCK_SIZE, 0

        x += dx; y += dy
        if x >= WIDTH or x < 0 or y >= HEIGHT or y < 0: game_close = True
        draw_background()
        pygame.draw.rect(screen, COLOR_HIGHLIGHT, [fx, fy, BLOCK_SIZE, BLOCK_SIZE], border_radius=8)

        snake_head = [x, y]
        snake_list.append(snake_head)
        if len(snake_list) > snake_length: del snake_list[0]
        for block in snake_list[:-1]:
            if block == snake_head: game_close = True

        draw_ducks(snake_list, dx, dy)
        mode_str = "OTOPILOT (A)" if ai_mode else "MANUEL (A)"
        score_txt = font_small.render(f"ÖRDEK: {user_name} | YAVRU: {snake_length-1} | MOD: {mode_str}", True, COLOR_TEXT)
        screen.blit(score_txt, [10, 10]); pygame.display.update()

        if x == fx and y == fy:
            fx = round(random.randrange(0, WIDTH - BLOCK_SIZE) / 20.0) * 20.0
            fy = round(random.randrange(0, HEIGHT - BLOCK_SIZE) / 20.0) * 20.0
            snake_length += 1
        clock.tick(speed)
    pygame.quit(); quit()

if __name__ == "__main__":
    player = input_name(); game_loop(player)