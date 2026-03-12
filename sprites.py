import pygame
import random

# These are the game screen size, same as in main.py
WIDTH = 800
HEIGHT = 600


class Player(pygame.sprite.Sprite):
    def __init__(self, image, player_num=1):
        super().__init__()
        self.player_num = player_num
        if image:
            self.image = pygame.transform.scale(image, (50, 50)) # Make player image 50x50
        else:
            self.image = pygame.Surface((50, 50)) # If no image, make a colored square
            self.image.fill((0, 255, 0) if player_num == 1 else (0, 0, 255)) # Player 1 is green, Player 2 is blue

        self.rect = self.image.get_rect()
        if player_num == 1:
            self.rect.centerx = WIDTH // 3 # Player 1 starts on the left side
        else:
            self.rect.centerx = (WIDTH // 3) * 2 # Player 2 starts on the right side

        self.rect.bottom = HEIGHT - 20 # Start near the bottom of the screen
        self.speed = 6 # How fast the player moves

    def update(self):
        # Check which keys are pressed to move the player
        keys = pygame.key.get_pressed()
        dx, dy = 0, 0 # No movement at first

        if self.player_num == 1:
            # Player 1 uses arrow keys
            if keys[pygame.K_LEFT]: dx = -self.speed
            if keys[pygame.K_RIGHT]: dx = self.speed
            if keys[pygame.K_UP]: dy = -self.speed
            if keys[pygame.K_DOWN]: dy = self.speed
        else:
            # Player 2 uses WASD keys
            if keys[pygame.K_a]: dx = -self.speed
            if keys[pygame.K_d]: dx = self.speed
            if keys[pygame.K_w]: dy = -self.speed
            if keys[pygame.K_s]: dy = self.speed

        self.rect.x += dx # Move player horizontally
        self.rect.y += dy # Move player vertically

        # Keep player inside the screen boundaries
        if self.rect.left < 0: self.rect.left = 0
        if self.rect.right > WIDTH: self.rect.right = WIDTH
        if self.rect.top < 0: self.rect.top = 0
        if self.rect.bottom > HEIGHT: self.rect.bottom = HEIGHT

    def shoot(self, all_sprites, bullets, bullet_img):
        # Make a new bullet and shoot it!
        bullet = Bullet(self.rect.centerx, self.rect.top, bullet_img)
        all_sprites.add(bullet) # Add bullet to all game things
        bullets.add(bullet) # Add bullet to just bullets group


class Enemy(pygame.sprite.Sprite):
    def __init__(self, image):
        super().__init__()
        if image:
            self.image = pygame.transform.scale(image, (45, 45)) # Make enemy image 45x45
        else:
            self.image = pygame.Surface((40, 40)) # If no image, make a red square
            self.image.fill((255, 0, 0))

        self.rect = self.image.get_rect()
        self.rect.x = random.randrange(WIDTH - self.rect.width) # Start at a random horizontal spot
        self.rect.y = random.randrange(-150, -50) # Start above the screen, so it falls down
        # How fast the enemy moves down and sideways
        self.speedy = random.randrange(2, 4)
        self.speedx = random.randrange(-1, 1)

    def update(self):
        # Move the enemy
        self.rect.y += self.speedy
        self.rect.x += self.speedx
        # If enemy goes off screen, move it back to the top
        if self.rect.top > HEIGHT + 10:
            self.rect.x = random.randrange(WIDTH - self.rect.width)
            self.rect.y = random.randrange(-150, -50)
            self.speedy = random.randrange(2, 4)


class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, image):
        super().__init__()
        if image:
            self.image = pygame.transform.scale(image, (10, 25)) # Make bullet image 10x25
        else:
            self.image = pygame.Surface((10, 20)) # If no image, make a yellow rectangle
            self.image.fill((255, 255, 0))
        self.rect = self.image.get_rect()
        self.rect.bottom = y # Start bullet at player\'s top
        self.rect.centerx = x # Center bullet with player
        self.speedy = -12 # Bullet moves up fast

    def update(self):
        # Move the bullet up
        self.rect.y += self.speedy
        # If bullet goes off screen, remove it
        if self.rect.bottom < 0:
            self.kill() # This removes the bullet from all groups


class Explosion(pygame.sprite.Sprite):
    def __init__(self, center, image):
        super().__init__()
        if image:
            self.image = pygame.transform.scale(image, (60, 60)) # Make explosion image 60x60
        else:
            self.image = pygame.Surface((60, 60)) # If no image, make an orange square
            self.image.fill((255, 100, 0))
        self.rect = self.image.get_rect()
        self.rect.center = center # Place explosion where something blew up
        self.spawn_time = pygame.time.get_ticks() # Remember when explosion started

    def update(self):
        # Explosion lasts for a short time (150 milliseconds)
        if pygame.time.get_ticks() - self.spawn_time > 150:
            self.kill() # Remove explosion after a short time
