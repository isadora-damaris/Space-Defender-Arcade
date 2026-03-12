import pygame
import sys
import random
import os
from sprites import Player, Enemy, Bullet, Explosion


def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


# Game settings
WIDTH = 800
HEIGHT = 600
FPS = 60

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)


class Game:
    def __init__(self):
        # Start Pygame and sound mixer
        pygame.init()
        pygame.mixer.init()
        # Set up the game screen
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("SPACE DEFENDER ARCADE")
        self.clock = pygame.time.Clock()

        # Where the font is located
        self.font_path = resource_path("assets/fonts/PressStart2P.ttf")
        # Sizes for different texts
        self.font_size_title = 36
        self.font_size_menu = 18
        self.font_size_small = 9

        self.load_fonts()

        # Game states: MENU, PLAYING, GAME OVER
        self.state = "MENU"
        self.running = True
        # Options for the main menu
        self.menu_options = ["START", "1 PLAYER", "2 PLAYERS"]
        self.menu_selection = 0
        self.num_players = 1 # Default to 1 player
        self.game_over_selection = 0  # 0 for YES, 1 for NO in game over screen

        # Store game images and sounds
        self.assets = {}
        self.sounds = {}
        self.load_assets()

    def load_fonts(self):
        # Load font from the file
        self.title_font = pygame.font.Font(self.font_path, self.font_size_title)
        self.menu_font = pygame.font.Font(self.font_path, self.font_size_menu)
        self.small_font = pygame.font.Font(self.font_path, self.font_size_small)

    def load_assets(self):
        # Folders where the images and sounds are
        img_dir = resource_path("assets/images")
        snd_dir = resource_path("assets/sounds")

        # Helper function to load images easily
        def load_img(name, scale=None, alpha=True):
            path = os.path.join(img_dir, name)
            if os.path.exists(path):
                img = pygame.image.load(path)
                # Make image transparent if needed
                img = img.convert_alpha() if alpha else img.convert()
                if scale: img = pygame.transform.scale(img, scale) # Resize image
                return img
            return None # If image not found

        # Load all game images
        self.assets["player1_ship"] = load_img("nave-espacial.png")
        self.assets["player2_ship"] = load_img("nave-espacial2.png")
        self.assets["bullet_img"] = load_img("raio-laser.png")
        self.assets["game_background"] = load_img("fundo.png", (WIDTH, HEIGHT), alpha=False)
        self.assets["menu_background"] = load_img("menu.png", (WIDTH, HEIGHT), alpha=False)
        self.assets["game_over_background"] = load_img("game-over.png", (WIDTH, HEIGHT), alpha=False)
        self.assets["explosion_img"] = load_img("explosao.png")

        # Load enemy images (there are a few different ones)
        self.assets["enemies"] = []
        for i in range(1, 7):
            img = load_img(f"obstaculo{i}.png")
            if img: self.assets["enemies"].append(img)

        # Try to load sounds, if they are not there, it's okay
        try:
            self.sounds["laser_sound"] = pygame.mixer.Sound(os.path.join(snd_dir, "laser.mp3"))
            self.sounds["explosion_sound"] = pygame.mixer.Sound(os.path.join(snd_dir, "explosion.wav"))
            self.sounds["game_over_sound"] = pygame.mixer.Sound(os.path.join(snd_dir, "game-over.mp3"))
            self.sounds["menu_music"] = os.path.join(snd_dir, "song-menu.mp3")
            self.sounds["game_music"] = os.path.join(snd_dir, "song-space.ogg")
        except:
            pass # If sound file is missing, no problem

    def draw_text_with_outline(self, text, font, color, outline_color, x, y):
        # This makes the text look cooler with an outline!
        # Draw the outline first, slightly shifted
        offsets = [(1, 1), (-1, -1), (1, -1), (-1, 1)]
        for ox, oy in offsets:
            outline_surf = font.render(text, True, outline_color)
            outline_rect = outline_surf.get_rect(center=(x + ox, y + oy))
            self.screen.blit(outline_surf, outline_rect)

        # Then draw the main text on top
        text_surf = font.render(text, True, color)
        text_rect = text_surf.get_rect(center=(x, y))
        self.screen.blit(text_surf, text_rect)

    def play_music(self, music_key):
        # Play background music, if it exists
        if music_key in self.sounds:
            try:
                pygame.mixer.music.load(self.sounds[music_key])
                pygame.mixer.music.play(-1) # Loop
            except:
                pass # If music file is missing, no problem

    def show_menu(self):
        # Show the main menu screen
        if self.assets["menu_background"]:
            self.screen.blit(self.assets["menu_background"], (0, 0))
        else:
            self.screen.fill(BLACK) # If no background image, just use black

        # Game title in the middle of the screen
        self.draw_text_with_outline("SPACE DEFENDER", self.title_font, WHITE, BLACK, WIDTH // 2, HEIGHT // 3)

        # Show menu options (Start, 1 Player, 2 Players)
        for i, option in enumerate(self.menu_options):
            color = YELLOW if i == self.menu_selection else WHITE # Highlight selected option
            text = f"> {option} <" if i == self.menu_selection else option
            self.draw_text_with_outline(text, self.menu_font, color, BLACK, WIDTH // 2, HEIGHT // 2 + (i * 45))

        # Player controls info
        instr1 = "1 PLAYER: ARROWS + SPACE SHOOTS"
        self.draw_text_with_outline(instr1, self.small_font, WHITE, BLACK, WIDTH // 2, HEIGHT - 70)
        instr2 = "2 PLAYERS: P1 (ARROWS) ENTER SHOOTS, P2 (WASD) SPACE SHOOTS"
        self.draw_text_with_outline(instr2, self.small_font, WHITE, BLACK, WIDTH // 2, HEIGHT - 50)
        instr3 = "USE ARROWS TO NAVIGATE MENU"
        self.draw_text_with_outline(instr3, self.small_font, WHITE, BLACK, WIDTH // 2, HEIGHT - 30)

        pygame.display.flip() # Show everything on screen

    def reset_game(self):
        # Set up a new game!
        self.all_sprites = pygame.sprite.Group() # All game things
        self.enemies = pygame.sprite.Group() # Just enemies
        self.bullets = pygame.sprite.Group() # Just bullets

        self.p1 = Player(self.assets["player1_ship"], 1) # Player 1
        self.all_sprites.add(self.p1)

        self.p2 = None
        if self.num_players == 2:
            self.p2 = Player(self.assets["player2_ship"], 2) # Player 2, if playing with two
            self.all_sprites.add(self.p2)

        # Make some enemies! (7 of them)
        for _ in range(7): self.spawn_enemy()

        self.score = 0 # Start score at zero
        self.play_music("game_music") # Play game music

    def spawn_enemy(self):
        # Make a new enemy and put it on screen
        img = random.choice(self.assets["enemies"]) if self.assets["enemies"] else None
        enemy = Enemy(img)
        self.all_sprites.add(enemy)
        self.enemies.add(enemy)

    def handle_events(self):
        # Check what the player is doing (pressing keys, closing game)
        for event in pygame.event.get():
            if event.type == pygame.QUIT: self.running = False # If player closes window, stop game

            if self.state == "MENU":
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP:
                        self.menu_selection = (self.menu_selection - 1) % len(self.menu_options) # Move menu selection up
                    elif event.key == pygame.K_DOWN:
                        self.menu_selection = (self.menu_selection + 1) % len(self.menu_options) # Move menu selection down
                    elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                        if self.menu_selection == 0:  # START selected
                            self.state = "PLAYING" # Start the game!
                            self.reset_game()
                        elif self.menu_selection == 1:  # 1 PLAYER selected
                            self.num_players = 1 # Set to 1 player
                            self.menu_selection = 0 # Reset selection
                        elif self.menu_selection == 2:  # 2 PLAYERS selected
                            self.num_players = 2 # Set to 2 players
                            self.menu_selection = 0 # Reset selection

            elif self.state == "PLAYING":
                if event.type == pygame.KEYDOWN:
                    # Check for shooting based on number of players
                    if self.num_players == 1 and event.key == pygame.K_SPACE: # In 1-player mode, P1 shoots with SPACE
                        self.p1.shoot(self.all_sprites, self.bullets, self.assets["bullet_img"])
                        if "laser_sound" in self.sounds: self.sounds["laser_sound"].play() # Play laser sound
                    elif self.num_players == 2: # In 2-player mode
                        if event.key == pygame.K_RETURN: # P1 shoots with ENTER
                            self.p1.shoot(self.all_sprites, self.bullets, self.assets["bullet_img"])
                            if "laser_sound" in self.sounds: self.sounds["laser_sound"].play() # Play laser sound
                        if event.key == pygame.K_SPACE: # P2 shoots with SPACE
                            self.p2.shoot(self.all_sprites, self.bullets, self.assets["bullet_img"])
                            if "laser_sound" in self.sounds: self.sounds["laser_sound"].play() # Play laser sound
                    # Press ESC to go back to menu
                    if event.key == pygame.K_ESCAPE:
                        self.state = "MENU" # Go to menu screen
                        pygame.mixer.music.stop() # Stop game music
                        self.play_music("menu_music") # Play menu music

            elif self.state == "GAME_OVER":
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_LEFT or event.key == pygame.K_RIGHT:
                        self.game_over_selection = 1 - self.game_over_selection # Toggle between YES/NO
                    elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                        if self.game_over_selection == 0:  # YES selected, play again
                            self.state = "PLAYING" # Start game again
                            self.reset_game()
                        else:  # NO selected, go to menu
                            self.state = "MENU" # Go to menu screen
                            self.play_music("menu_music") # Play menu music

    def update(self):
        # Update all game things if playing
        if self.state == "PLAYING":
            self.all_sprites.update()

            # Check if bullets hit enemies
            hits = pygame.sprite.groupcollide(self.enemies, self.bullets, True, True) # Enemies disappear, bullets disappear
            for hit in hits:
                self.score += 10 # Get points for hitting enemy
                if "explosion_sound" in self.sounds: self.sounds["explosion_sound"].play() # Play explosion sound
                self.all_sprites.add(Explosion(hit.rect.center, self.assets["explosion_img"])) # Show explosion
                self.spawn_enemy() # Make a new enemy

            # Check if player hits enemy
            p1_hit = pygame.sprite.spritecollide(self.p1, self.enemies, False) # Did player 1 hit an enemy?
            p2_hit = pygame.sprite.spritecollide(self.p2, self.enemies, False) if self.p2 else [] # Did player 2 hit an enemy?

            if p1_hit or p2_hit:
                center = self.p1.rect.center if p1_hit else self.p2.rect.center # Where did the hit happen?
                self.all_sprites.add(Explosion(center, self.assets["explosion_img"])) # Show explosion
                self.state = "GAME_OVER" # Game over!
                pygame.mixer.music.stop() # Stop game music
                if "game_over_sound" in self.sounds: self.sounds["game_over_sound"].play() # Play game over sound

    def draw(self):
        # Draw everything on the screen
        if self.state == "MENU":
            self.show_menu() # Show menu screen
        elif self.state == "PLAYING":
            if self.assets["game_background"]:
                self.screen.blit(self.assets["game_background"], (0, 0)) # Draw background image
            else:
                self.screen.fill(BLACK) # Or just black background
            self.all_sprites.draw(self.screen) # Draw all game things
            self.draw_text_with_outline(f"SCORE: {self.score}", self.small_font, WHITE, BLACK, 100, 30) # Show score
            pygame.display.flip() # Show everything on screen
        elif self.state == "GAME_OVER":
            if self.assets["game_over_background"]:
                self.screen.blit(self.assets["game_over_background"], (0, 0)) # Draw game over background
            else:
                self.screen.fill(BLACK) # Or just black background

            self.draw_text_with_outline("GAME OVER", self.title_font, WHITE, RED, WIDTH // 2, HEIGHT // 3) # Game Over title
            self.draw_text_with_outline("PLAY AGAIN?", self.menu_font, WHITE, BLACK, WIDTH // 2, HEIGHT // 2) # Ask to play again

            yes_color = YELLOW if self.game_over_selection == 0 else WHITE # Highlight YES
            no_color = YELLOW if self.game_over_selection == 1 else WHITE # Highlight NO

            self.draw_text_with_outline("YES", self.menu_font, yes_color, BLACK, WIDTH // 2 - 80, HEIGHT // 2 + 80) # YES option
            self.draw_text_with_outline("NO", self.menu_font, no_color, BLACK, WIDTH // 2 + 80, HEIGHT // 2 + 80) # NO option

            pygame.display.flip() # Show everything on screen

    def run(self):
        # This is the main game loop!
        self.play_music("menu_music") # Start with menu music
        while self.running:
            self.handle_events() # Check for player actions
            self.update() # Update game things
            self.draw() # Draw game things
            self.clock.tick(FPS) # Keep game speed steady
        pygame.quit() # Stop pygame
        sys.exit() # Close the game window


if __name__ == "__main__":
    game = Game() # Make a new game
    game.run() # Start the game!
