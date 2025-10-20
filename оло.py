import pygame
import time
import random
import requests
import io
import threading
import math

# Initialize Pygame
pygame.init()

# Set up the display
screen_width = 800
screen_height = 600
screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption("Disturbing Photo Game with VHS Effect")

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GRAY = (100, 100, 100)
LIGHT_GRAY = (200, 200, 200)
BLUE = (0, 100, 200)
GREEN = (0, 255, 0)

# Volumes
music_vol = 0.5
sfx_vol = 1.0

# Default fonts
font = pygame.font.Font(None, 48)
small_font = pygame.font.Font(None, 24)
# VHS overlay font
vhs_font = pygame.font.Font(None, 32)

# Resources to load
scream_sound = None
insert_tape_sound = None
ambient_data = None
photos_calm = [None] * 4
photos_eerie = [None] * 4
photos_terrifying = [None] * 4
jumpscare_image = None

# Global progress variables
loaded = 0
total_resources = 1 + 1 + 1 + 4 + 4 + 4 + 1  # insert_tape, scream, ambient, 4 calm, 4 eerie, 4 terrifying, jumpscare

# URLs (updated with more reliable ones from search)
insert_tape_url = "http://soundbible.com/grab.php?id=1968&type=wav"  # VHS insert sound
scream_url = "http://soundbible.com/grab.php?id=428&type=wav"
ambient_url = "http://soundbible.com/grab.php?id=2070&type=wav"
calm_urls = [
    "https://i.redd.it/oyifsd0t7i7a1.jpg",
    "https://preview.redd.it/utm2o1d2dts91.jpg?width=640&crop=smart&auto=webp&s=39fc3e3ae5f2b97fe5adc8528831275f70bece9e",
    "https://f4.bcbits.com/img/a1856969380_10.jpg",
    "https://i.kym-cdn.com/photos/images/original/002/239/787/5a1.jpg"
]
eerie_urls = [
    "https://cdn.hswstatic.com/gif/liminal-spaces1.jpg",
    "https://www.boredpanda.com/blog/wp-content/uploads/2024/09/66eab59d90048_surreal-eerie-liminal-places.jpg",
    "https://img.buzzfeed.com/buzzfeed-static/static/2025-04/22/01/subbuzz/6OP04VAt1.jpg?downsize=700%3A%2A&output-quality=auto&output-format=auto",
    "https://i.redd.it/creepy-liminal-spaces-v0-tbuu8vtvroa91.jpg?width=3000&format=pjpg&auto=webp&s=dbb4809a9d97d5247c9caac09692c53defeeee5f"
]
terrifying_urls = [
    "https://cdn2.unrealengine.com/welcome-to-the-terrifying-liminal-spaces-of-the-backrooms-1920x1080-775916748779.jpg",
    "https://cdn2.unrealengine.com/welcome-to-the-terrifying-liminal-spaces-of-the-backrooms-bots-1920x1080-c23da0401884.jpg",
    "https://cdn.nerdist.com/wp-content/uploads/2022/03/22142353/Backrooms-horror-short.jpg",
    "http://nathalielawhead.com/noodles/newhorrorgames/postheader.jpg"
]
jumpscare_url = "https://i.ytimg.com/vi/eyVtaOPjDQA/maxresdefault.jpg"

# Loading function with progress
def load_resource(url, is_sound=False, is_music=False):
    global loaded
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            data = io.BytesIO(response.content)
            if is_sound:
                sound = pygame.mixer.Sound(data)
                sound.set_volume(sfx_vol)
                return sound
            elif is_music:
                return data
            else:
                return pygame.image.load(data)
    except:
        pass
    finally:
        loaded += 1
    return None

# Thread for loading
def load_all_resources():
    global scream_sound, insert_tape_sound, ambient_data, photos_calm, photos_eerie, photos_terrifying, jumpscare_image

    # Load insert tape sound
    insert_tape_sound = load_resource(insert_tape_url, is_sound=True)

    # Load scream
    scream_sound = load_resource(scream_url, is_sound=True)

    # Load ambient
    ambient_data = load_resource(ambient_url, is_music=True)

    # Load calm photos
    for i, url in enumerate(calm_urls):
        img = load_resource(url)
        photos_calm[i] = pygame.transform.scale(img, (200, 150)) if img else None

    # Load eerie photos
    for i, url in enumerate(eerie_urls):
        img = load_resource(url)
        photos_eerie[i] = pygame.transform.scale(img, (200, 150)) if img else None

    # Load terrifying photos
    for i, url in enumerate(terrifying_urls):
        img = load_resource(url)
        photos_terrifying[i] = pygame.transform.scale(img, (200, 150)) if img else None

    # Load jumpscare
    img = load_resource(jumpscare_url)
    jumpscare_image = pygame.transform.scale(img, (screen_width, screen_height)) if img else None

# Loading screen
def show_loading_screen():
    clock = pygame.time.Clock()
    dots = ["", ".", "..", "..."]
    i = 0
    bar_rect = pygame.Rect(screen_width // 4, screen_height // 2 + 50, screen_width // 2, 20)

    while loading_thread.is_alive() or loaded < total_resources:
        screen.fill(BLACK)
        display_text("Loading" + dots[i % 4], (screen_width // 2, screen_height // 2 - 50), WHITE, font)
        i += 1

        pygame.draw.rect(screen, GRAY, bar_rect)
        progress_width = int((loaded / total_resources) * bar_rect.width)
        filled_rect = pygame.Rect(bar_rect.x, bar_rect.y, progress_width, bar_rect.height)
        pygame.draw.rect(screen, WHITE, filled_rect)

        draw_vhs_overlay()
        pygame.display.flip()
        clock.tick(2)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()

    # Load music
    if ambient_data:
        try:
            pygame.mixer.music.load(ambient_data)
            pygame.mixer.music.set_volume(music_vol)
            pygame.mixer.music.play(-1)
        except:
            pass

# Subliminal messages
subliminal_messages = [
    "All is calm...",
    "Something feels off...",
    "Shadows are moving...",
    "It's getting closer...",
    "Run!"
]

# Improved VHS/TV distortion effect
def apply_tv_distortion(screen, intensity="medium"):
    width, height = screen.get_size()
    glitch_surface = screen.copy()

    # Scanlines
    scanline_alpha = {"minimum": 40, "medium": 60, "maximum": 80}.get(intensity, 60)
    scanline_surface = pygame.Surface((width, height), pygame.SRCALPHA)
    for y in range(0, height, 2):  # Closer lines for TV feel
        alpha = scanline_alpha if y % 4 == 0 else scanline_alpha // 2
        pygame.draw.line(scanline_surface, (0, 0, 0, alpha), (0, y), (width, y))
    glitch_surface.blit(scanline_surface, (0, 0))

    # Flicker
    flicker_chance = {"minimum": 30, "medium": 20, "maximum": 10}.get(intensity, 20)
    if random.randint(0, flicker_chance) == 0:
        flicker_surface = pygame.Surface((width, height), pygame.SRCALPHA)
        flicker_surface.fill((random.randint(200, 255), random.randint(200, 255), random.randint(200, 255), random.randint(10, 30)))
        glitch_surface.blit(flicker_surface, (0, 0))

    # Horizontal shift (TV roll)
    shift_chance = {"minimum": 0.05, "medium": 0.1, "maximum": 0.2}.get(intensity, 0.1)
    if random.random() < shift_chance:
        shift = random.randint(-5, 5)
        step = random.randint(1, 3)
        max_slice = 3
        for y in range(0, height - max_slice, step):
            slice_height = random.randint(1, max_slice)
            if y + slice_height <= height:
                slice_copy = glitch_surface.subsurface((0, y, width, slice_height)).copy()
                glitch_surface.blit(slice_copy, (shift, y))

    # Static noise
    static_chance = {"minimum": 0.1, "medium": 0.3, "maximum": 0.5}.get(intensity, 0.3)
    static_surface = pygame.Surface((width, height), pygame.SRCALPHA)
    noise_count = {"minimum": 1000, "medium": 2000, "maximum": 4000}.get(intensity, 2000)
    for _ in range(noise_count):
        x = random.randint(0, width - 1)
        y = random.randint(0, height - 1)
        gray = random.randint(0, 255)
        alpha = random.randint(5, 20) if random.random() < static_chance else 0
        if alpha > 0:
            static_surface.set_at((x, y), (gray, gray, gray, alpha))
    glitch_surface.blit(static_surface, (0, 0))

    # Screen curvature/warp (simple, bounded)
    warp_chance = {"minimum": 0.02, "medium": 0.05, "maximum": 0.1}.get(intensity, 0.05)
    if random.random() < warp_chance:
        # Simulate edge distortion
        for x in range(0, width, 10):
            for y in range(0, height, 10):
                dx = int((x - width // 2) / (width // 2) * random.randint(-2, 2))
                dy = int((y - height // 2) / (height // 2) * random.randint(-2, 2))
                new_x = max(0, min(width - 1, x + dx))
                new_y = max(0, min(height - 1, y + dy))
                color = glitch_surface.get_at((x, y))
                glitch_surface.set_at((new_x, new_y), color)

    screen.blit(glitch_surface, (0, 0))

# Display text
def display_text(text, pos, color=WHITE, font=font, center=True):
    text_surface = font.render(text, True, color)
    text_rect = text_surface.get_rect(center=pos) if center else text_surface.get_rect(topleft=pos)
    screen.blit(text_surface, text_rect)

# Format time like: AM 11:55 / MAR. 23 2020
def get_vhs_timestamp_lines(struct_time=None):
    if struct_time is None:
        struct_time = time.localtime()
    months = [
        "JAN.", "FEB.", "MAR.", "APR.", "MAY.", "JUN.",
        "JUL.", "AUG.", "SEP.", "OCT.", "NOV.", "DEC."
    ]
    hour24 = struct_time.tm_hour
    ampm = "AM" if hour24 < 12 else "PM"
    hour12 = hour24 % 12 or 12
    time_line = f"{ampm} {hour12:02d}:{struct_time.tm_min:02d}"
    date_line = f"{months[struct_time.tm_mon - 1]} {struct_time.tm_mday:02d} {struct_time.tm_year}"
    return time_line, date_line

# Draw PLAY and timestamp at left edges
def draw_vhs_overlay():
    time_line, date_line = get_vhs_timestamp_lines()
    display_text("PLAY ▶", (12, 10), WHITE, vhs_font, center=False)
    display_text(time_line, (12, screen_height - 56), WHITE, vhs_font, center=False)
    display_text(date_line, (12, screen_height - 28), WHITE, vhs_font, center=False)

# Draw image with hover animation
def draw_photo_with_hover(photo_surface, top_left_pos, hovered):
    rect = pygame.Rect(top_left_pos[0], top_left_pos[1], 200, 150)
    if not photo_surface:
        pygame.draw.rect(screen, WHITE, rect, 2)
        display_text("Photo", (rect.x + 6, rect.y + 6), WHITE, small_font, center=False)
        return rect

    if not hovered:
        border_rect = rect.inflate(10, 10)
        pygame.draw.rect(screen, WHITE, border_rect, 2)
        screen.blit(photo_surface, rect.topleft)
        return rect

    # Hovered: slight zoom, tilt and chromatic layers
    t = pygame.time.get_ticks() / 1000.0
    scale = 1.06 + 0.02 * math.sin(t * 8.0)
    new_w = int(200 * scale)
    new_h = int(150 * scale)
    enlarged = pygame.transform.smoothscale(photo_surface, (new_w, new_h))
    angle = math.sin(t * 10.0) * 0.8
    enlarged = pygame.transform.rotate(enlarged, angle)
    draw_x = rect.x - (new_w - 200) // 2
    draw_y = rect.y - (new_h - 150) // 2
    # Chromatic aberration
    layer_c = enlarged.copy(); layer_c.fill((0, 255, 255), special_flags=pygame.BLEND_RGB_ADD)
    layer_r = enlarged.copy(); layer_r.fill((255, 0, 0), special_flags=pygame.BLEND_RGB_ADD)
    screen.blit(layer_c, (draw_x - 1, draw_y))
    screen.blit(layer_r, (draw_x + 1, draw_y))
    screen.blit(enlarged, (draw_x, draw_y))
    # Occasional glitch stripe
    if random.random() < 0.15:
        stripe_y = draw_y + random.randint(0, new_h - 6)
        pygame.draw.rect(screen, (0, 255, 200), (draw_x - 6, stripe_y, new_w + 12, 3))
    return rect
# Slider class for settings
class Slider:
    def __init__(self, x, y, w, h, min_val, max_val, initial_val, label):
        self.rect = pygame.Rect(x, y, w, h)
        self.min = min_val
        self.max = max_val
        self.val = initial_val
        self.label = label
        self.dragging = False

    def draw(self):
        # Bar
        pygame.draw.rect(screen, GRAY, self.rect)
        # Knob
        knob_x = self.rect.x + int((self.val - self.min) / (self.max - self.min) * self.rect.w)
        pygame.draw.circle(screen, WHITE, (knob_x, self.rect.centery), self.rect.h // 2)
        # Label
        display_text(f"{self.label}: {self.val:.1f}", (self.rect.x, self.rect.y - 30), WHITE, small_font)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                self.dragging = True
        elif event.type == pygame.MOUSEBUTTONUP:
            self.dragging = False
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            rel_x = max(0, min(self.rect.w, event.pos[0] - self.rect.x))
            self.val = self.min + (rel_x / self.rect.w) * (self.max - self.min)

# Button class
class Button:
    def __init__(self, text, pos, size, color, hover_color, action):
        self.text = text
        self.pos = pos
        self.size = size
        self.color = color
        self.hover_color = hover_color
        self.action = action
        self.rect = pygame.Rect(pos, size)
        self.hovered = False

    def draw(self):
        color = self.hover_color if self.hovered else self.color
        pygame.draw.rect(screen, color, self.rect, 0, 10)
        display_text(self.text, (self.rect.centerx, self.rect.centery), BLACK, small_font)

    def check_hover(self, mouse_pos):
        self.hovered = self.rect.collidepoint(mouse_pos)

    def check_click(self):
        if self.hovered:
            return self.action
        return None

# Tape insert transition
def tape_insert_transition():
    if insert_tape_sound:
        insert_tape_sound.play()
    for i in range(20):
        # Simulate tape insert with screen shake and noise
        screen.fill(BLACK)
        shake_x = random.randint(-5, 5)
        shake_y = random.randint(-5, 5)
        apply_tv_distortion(screen, "maximum")
        pygame.display.flip()
        time.sleep(0.05)

# Fade transition
def fade_transition(duration=1000, fade_in=False):
    fade_surface = pygame.Surface((screen_width, screen_height)).convert_alpha()
    fade_surface.fill(BLACK)
    start_alpha = 0 if fade_in else 255
    end_alpha = 255 if not fade_in else 0
    step = 5 if not fade_in else -5
    for alpha in range(start_alpha, end_alpha + step, step):
        fade_surface.set_alpha(abs(alpha))
        screen.blit(fade_surface, (0, 0))
        pygame.display.flip()
        time.sleep(duration / 255 / 1000)

# Settings screen
def settings_screen():
    global music_vol, sfx_vol
    clock = pygame.time.Clock()
    music_slider = Slider(200, 200, 400, 20, 0.0, 1.0, music_vol, "Music Volume")
    sfx_slider = Slider(200, 250, 400, 20, 0.0, 1.0, sfx_vol, "SFX Volume")
    buttons = [
        Button("Back", (screen_width // 2 - 100, 350), (200, 50), GRAY, LIGHT_GRAY, "back")
    ]
    while True:
        screen.fill(BLACK)
        display_text("Settings", (screen_width // 2, 100), WHITE, font)
        display_text("Stop", (screen_width - 60, 20), WHITE, small_font)
        pygame.draw.rect(screen, RED, (screen_width - 40, 10, 20, 20))  # Stop icon

        music_slider.draw()
        sfx_slider.draw()

        mouse_pos = pygame.mouse.get_pos()
        for button in buttons:
            button.check_hover(mouse_pos)
            button.draw()

        apply_tv_distortion(screen, "minimum")
        draw_vhs_overlay()
        pygame.display.flip()
        clock.tick(60)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            if event.type == pygame.MOUSEBUTTONDOWN and screen_width - 40 <= mouse_pos[0] <= screen_width - 20 and 10 <= mouse_pos[1] <= 30:
                return "quit"
            music_slider.handle_event(event)
            sfx_slider.handle_event(event)
            if event.type == pygame.MOUSEBUTTONDOWN:
                for button in buttons:
                    action = button.check_click()
                    if action:
                        music_vol = music_slider.val
                        sfx_vol = sfx_slider.val
                        if ambient_data:
                            pygame.mixer.music.set_volume(music_vol)
                        if insert_tape_sound:
                            insert_tape_sound.set_volume(sfx_vol)
                        if scream_sound:
                            scream_sound.set_volume(sfx_vol)
                        return action

# Intro screen with tape insert
def intro_screen():
    tape_insert_transition()
    clock = pygame.time.Clock()
    start_time = time.time()
    story_text = [
        "You find yourself in an endless maze of familiar yet empty rooms...",
        "Memories flicker like old VHS tapes...",
        "Choose the images that disturb you the most...",
        "But beware, your choices may lead to something terrifying.",
        "Click to continue..."
    ]
    line = 0
    while True:
        screen.fill(BLACK)
        for i, text in enumerate(story_text[:line + 1]):
            display_text(text, (screen_width // 2, 100 + i * 50), WHITE, small_font)
        display_text("Play", (screen_width - 60, 20), WHITE, small_font)
        pygame.draw.polygon(screen, GREEN, [(screen_width - 40, 10), (screen_width - 40, 30), (screen_width - 20, 20)])  # Play triangle
        apply_tv_distortion(screen, "minimum")
        draw_vhs_overlay()
        pygame.display.flip()
        clock.tick(60)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            if event.type == pygame.MOUSEBUTTONDOWN or event.type == pygame.KEYDOWN:
                line += 1
                if line >= len(story_text):
                    fade_transition()
                    return "start"

# Main menu
def main_menu():
    clock = pygame.time.Clock()
    buttons = [
        Button("Start", (screen_width // 2 - 100, 200), (200, 50), GRAY, LIGHT_GRAY, "start"),
        Button("Settings", (screen_width // 2 - 100, 270), (200, 50), GRAY, LIGHT_GRAY, "settings"),
        Button("Quit", (screen_width // 2 - 100, 340), (200, 50), GRAY, LIGHT_GRAY, "quit")
    ]
    while True:
        screen.fill(BLACK)
        display_text("Disturbing Photo Game", (screen_width // 2, 100), WHITE, font)
        display_text("Choose wisely...", (screen_width // 2, 150), RED, small_font)
        display_text("Stop", (screen_width - 60, 20), WHITE, small_font)
        pygame.draw.rect(screen, RED, (screen_width - 40, 10, 20, 20))  # Stop icon

        mouse_pos = pygame.mouse.get_pos()
        for button in buttons:
            button.check_hover(mouse_pos)
            button.draw()

        apply_tv_distortion(screen, "minimum")
        draw_vhs_overlay()
        pygame.display.flip()
        clock.tick(60)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            if event.type == pygame.MOUSEBUTTONDOWN and screen_width - 40 <= mouse_pos[0] <= screen_width - 20 and 10 <= mouse_pos[1] <= 30:
                return "quit"
            if event.type == pygame.MOUSEBUTTONDOWN:
                for button in buttons:
                    action = button.check_click()
                    if action:
                        if action == "settings":
                            settings_action = settings_screen()
                            if settings_action == "quit":
                                return "quit"
                        else:
                            return action

# Game screen with old layout and no repeats (shuffle)
def game_screen():
    clock = pygame.time.Clock()
    level = 1
    max_levels = 10
    frame_count = 0
    start_time = time.time()
    positions = [(150, 150), (450, 150), (150, 350), (450, 350)]  # Old layout
    choices = []

    # Shuffle lists to avoid repeats
    random.shuffle(photos_calm)
    random.shuffle(photos_eerie)
    random.shuffle(photos_terrifying)

    while level <= max_levels:
        # Distort title
        glitch_chars = ['i', '1', '!', 'e', '3', 'a', '@', 'o', '0', 't', '7']
        title = f"L{ random.choice(glitch_chars) if random.random() < 0.3 else 'e' }v{ random.choice(glitch_chars) if random.random() < 0.3 else 'e' }l {level}: D{ random.choice(glitch_chars) if random.random() < 0.3 else 'i' }sturbing Ph{ random.choice(glitch_chars) if random.random() < 0.3 else 'o' }to Gam{ random.choice(glitch_chars) if random.random() < 0.3 else 'e' }"
        pygame.display.set_caption(title)

        if level <= 3:
            intensity = "minimum"
            current_photos = photos_calm.copy()  # Copy to shuffle per level
            random.shuffle(current_photos)
        elif level <= 7:
            intensity = "medium"
            current_photos = photos_eerie.copy()
            random.shuffle(current_photos)
        else:
            intensity = "maximum"
            current_photos = photos_terrifying.copy()
            random.shuffle(current_photos)
        message_index = min((level - 1) // 2, len(subliminal_messages) - 1)
        subliminal_msg = subliminal_messages[message_index]

        selected = None
        while selected is None:
            screen.fill(BLACK)
            display_text(f"Level {level}/10: Which photo disturbs you?", (screen_width // 2, 50), WHITE, font)

            # Display photos with hover animation
            mouse_pos = pygame.mouse.get_pos()
            for i, (photo, pos) in enumerate(zip(current_photos, positions)):
                rect = pygame.Rect(pos[0], pos[1], 200, 150)
                hovered = rect.collidepoint(mouse_pos)
                draw_photo_with_hover(photo, pos, hovered)

            frame_count += 1
            if frame_count % 150 == 0:  # Rarer, every ~2.5 seconds at 60 FPS
                display_text(subliminal_msg, (screen_width // 2, screen_height // 2), RED, font)
                pygame.display.flip()
                time.sleep(0.02)  # Slightly longer flash
                screen.fill(BLACK)
                display_text(f"Level {level}/10: Which photo disturbs you?", (screen_width // 2, 50), WHITE, font)
                for i, (photo, pos) in enumerate(zip(current_photos, positions)):
                    if photo:
                        border_rect = pygame.Rect(pos[0]-5, pos[1]-5, 210, 160)
                        pygame.draw.rect(screen, WHITE, border_rect, 2)
                        screen.blit(photo, pos)
                    else:
                        pygame.draw.rect(screen, WHITE, pygame.Rect(pos[0], pos[1], 200, 150), 2)
                        display_text(f"Photo {i+1}", (pos[0] + 100, pos[1] + 75), WHITE, small_font)

            apply_tv_distortion(screen, intensity)
            draw_vhs_overlay()
            pygame.display.flip()
            clock.tick(60)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "quit"
                if event.type == pygame.MOUSEBUTTONDOWN:
                    mx, my = pygame.mouse.get_pos()
                    for i, pos in enumerate(positions):
                        if pos[0] < mx < pos[0] + 200 and pos[1] < my < pos[1] + 150:
                            selected = i
                            choices.append(selected)
                            screen.fill(BLACK)
                            display_text(f"You chose photo {selected + 1}. The tape rewinds...", (screen_width // 2, screen_height // 2), RED, small_font)
                            apply_tv_distortion(screen, intensity)
                            pygame.display.flip()
                            time.sleep(1.5)
                            tape_insert_transition()  # Tape insert between levels
                            level += 1
                            break

    # End with special message
    screen.fill(BLACK)
    display_text("The end of the tape approaches...", (screen_width // 2, screen_height // 2), RED, font)
    apply_tv_distortion(screen, "maximum")
    pygame.display.flip()
    time.sleep(2)
    return "jumpscare"

# Jumpscare with enhanced effect (red fade then shake with image and sound)
def jumpscare():
    fade_transition(500)  # Fade to black then red
    screen.fill(RED)
    pygame.display.flip()
    time.sleep(0.5)  # Show red screen briefly
    if jumpscare_image:
        screen.blit(jumpscare_image, (0, 0))
    if insert_tape_sound:
        insert_tape_sound.play()  # Rewind sound before scare
    time.sleep(0.5)
    if scream_sound:
        scream_sound.play()
    for i in range(30):  # Intense shake and distortion during scare
        temp_surface = screen.copy()
        apply_tv_distortion(temp_surface, "maximum")
        shake_x = random.randint(-10, 10)
        shake_y = random.randint(-10, 10)
        screen.blit(temp_surface, (shake_x, shake_y))
        pygame.display.flip()
        time.sleep(0.05)
    fade_transition(1000)

# Main
def main():
    global loading_thread
    loading_thread = threading.Thread(target=load_all_resources)
    loading_thread.start()
    show_loading_screen()

    state = "menu"
    while True:
        if state == "menu":
            action = main_menu()
            if action == "quit":
                break
            elif action == "start":
                fade_transition()
                intro_action = intro_screen()
                if intro_action == "quit":
                    break
                state = "game"
        elif state == "game":
            action = game_screen()
            if action == "quit":
                break
            elif action == "jumpscare":
                jumpscare()
                break

    pygame.quit()

if __name__ == "__main__":
    main()
