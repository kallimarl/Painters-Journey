import pygame
from sys import exit
import os
import random
import Map_File

Tile_Size = 32
Row_Count = 19
Column_Count = 19
Game_Width= Tile_Size * Column_Count
Game_Length = Tile_Size * Row_Count
Game_Map = Map_File.Game_Map

Player_X = Game_Width/2
Player_Y = Game_Length/2
Player_Width = 62
Player_Jump_Width = 62
Player_Jump_Height = 70
Player_Shoot_Width = 62
Player_Jump_Shoot_Width = 58
Player_Height = 60
Player_Walk_Width = 48
Player_Walk_Shoot_Width = 70

Player_Distance = 3

Gravity = 0.5
Friction = 0.4
Player_Velocity_X = 5
Player_Velocity_Y = -11

Player_Paintball_Width = 16
Player_Paintball_Height = 12
Player_Paintball_Velocity_X = 8

Bot_Width = 41
Bot_Height = 35
Bot_Velocity_y = 2
Bot_Velocity_x = 4


Bullet_Width = 12
Bullet_Height = 12
Bullet_Velocity_X = 2
Bullet_Velocity_Y = 2

Double_Heart_Width = 20
Double_Heart_Height = 24
Big_Heart_Width = 28
Big_Heart_Height = 32
Powerup_Velocity_Y = -11

def load_image(image_name, scale=None):
    image = pygame.image.load(os.path.join("images", image_name))
    if scale is not None:
        image = pygame.transform.scale(image, scale)
    return image

background_image = load_image("background-pj.png")
player_image_right = load_image("painter-right.png", (Player_Width, Player_Height))
player_image_left = load_image("painter-left.png", (Player_Width, Player_Height))

player_image_jump_right = load_image("painter-right-jump.png", (Player_Jump_Width, Player_Jump_Height))
player_image_jump_left = load_image("painter-left-jump.png", (Player_Jump_Width, Player_Jump_Height))

player_image_shoot_right = load_image("painter-right-shoot.png", (Player_Shoot_Width, Player_Height))
player_image_shoot_left = load_image("painter-left-shoot.png", (Player_Shoot_Width, Player_Height))
player_image_jump_shoot_left = load_image("painter-left-jump-shoot.png", (Player_Jump_Shoot_Width, Player_Height))
player_image_jump_shoot_right = load_image("painter-right-jump-shoot.png", (Player_Jump_Shoot_Width, Player_Height))

ground_tile_image = load_image("ground-tile.png", (Tile_Size, Tile_Size))
grass_tile_image = load_image("grass-tile.png", (Tile_Size, Tile_Size))
floor_tile_image = load_image("floor-tile.png", (Tile_Size, Tile_Size))

bot_image_left = load_image("bot-left.png", (Bot_Width, Bot_Height))
bot_image_right = load_image("bot-right.png", (Bot_Width, Bot_Height))
bot_image = load_image("bot-sprite.png", (Bot_Width, Bot_Height))

paintball_image = load_image("paintball.png", (Player_Paintball_Width, Player_Paintball_Height))
bullet_image = load_image("bot-bullet.png", (Bullet_Width, Bullet_Height))

double_heart_image = load_image ("double-heart.png", (Double_Heart_Width, Double_Heart_Height))
big_heart_image = load_image ("big-heart.png", (Big_Heart_Width, Big_Heart_Height))

bot_spike_image = load_image("bot-spike.png", (Tile_Size, Tile_Size))

player_image_walk_right = [load_image(f"painter-right-walk{i}.png", (Player_Walk_Width, Player_Height)) for i in range(4)]
player_image_walk_left = [load_image(f"painter-left-walk{i}.png", (Player_Walk_Width, Player_Height)) for i in range(4)]
player_image_walk_right_shoot = [load_image(f"painter-right-walk{i}-shoot.png", (Player_Walk_Shoot_Width, Player_Height)) for i in range(4)]
player_image_walk_left_shoot = [load_image(f"painter-left-walk{i}-shoot.png", (Player_Walk_Shoot_Width, Player_Height)) for i in range(4)]

pygame.init()
window = pygame.display.set_mode((Game_Width, Game_Length))
pygame.display.set_caption("Painter's Journey")
pygame.display.set_icon(player_image_right)
clock = pygame.time.Clock()
pygame.font.init()
game_font = pygame.font.SysFont("aerial", 40)
end_game = False

Invincible_End = pygame.USEREVENT + 0
Shooting_End = pygame.USEREVENT + 1

class Player(pygame.Rect):
    class Paintball(pygame.Rect):
        def __init__(self):
            if player.direction == "left":
                pygame.Rect.__init__(self, player.x, player.y + Tile_Size/2, Player_Paintball_Width, Player_Paintball_Height)
                self.velocity_x = -Player_Paintball_Velocity_X
                self.image = paintball_image

            elif player.direction == "right":
                pygame.Rect.__init__(self, player.x + player.width, player.y + Tile_Size/2, Player_Paintball_Width, Player_Paintball_Height)
                self.velocity_x = Player_Paintball_Velocity_X
                self.image = paintball_image
            self.used = False

    def __init__(self):
        pygame.Rect.__init__(self, Player_X, Player_Y, Player_Width, Player_Height)
        self.image = player_image_right
        self.velocity_x = 0
        self.velocity_y = 0
        self.direction = "right"
        self.jumping = False
        self.invincibility = False
        self.full_health = 30
        self.health = self.full_health
        self.shooting = False
        self.paintballs = []
        self.kills = 0
        self.walking = False
        self.current_walk_index = 0
        self.last_updated_walk_index = pygame.time.get_ticks()

    def update_image(self):
        if self.walking and not self.jumping:
            if self.shooting:
                if self.direction == "right":
                    self.image = player_image_walk_right_shoot[self.current_walk_index]
                elif self.direction == "left":
                    self.image = player_image_walk_left_shoot[self.current_walk_index]

            else:
                if self.direction == "right":
                    self.image = player_image_walk_right[self.current_walk_index]
                elif self.direction == "left":
                    self.image = player_image_walk_left[self.current_walk_index]
            self.update_walking_animation()
        else:
            self.current_walk_index = 0

            if self.shooting and self.jumping:
                if self.direction == "right":
                    self.image = player_image_jump_shoot_right
                elif self.direction == "left":
                    self.image = player_image_jump_shoot_left
            elif self.shooting:
                if self.direction == "right":
                    self.image = player_image_shoot_right
                elif self.direction == "left":
                    self.image = player_image_shoot_left        
            elif self.jumping:
                if self.direction == "right":
                    self.image = player_image_jump_right
                elif self.direction == "left":
                    self.image = player_image_jump_left
            else: 
                if self.direction == "right":
                    self.image = player_image_right
                elif self.direction == "left":
                    self.image = player_image_left

    def update_walking_animation(self):
        now = pygame.time.get_ticks()
        if now - self.last_updated_walk_index > 250:
            self.last_updated_walk_index = now
            self.current_walk_index = (self.current_walk_index + 1) % len(player_image_walk_right)

    def set_invincible(self, milliseconds=750):
        self.invincibility = True
        pygame.time.set_timer(Invincible_End, milliseconds, 1)
   
    def set_shooting(self):
        if not self.shooting:
            self.shooting = True
            self.paintballs.append(Player.Paintball())
            pygame.time.set_timer(Shooting_End, 300, 1)

class Bot(pygame.Rect):
       class Bullet(pygame.Rect):
           def __init__(self, bot, velocity_y):
               if bot.direction == "left":
                   pygame.Rect.__init__(self, bot.x, bot.y + Tile_Size/2, Bullet_Width, Bullet_Height)
                   self.velocity_x = -Bullet_Velocity_X
               elif bot.direction == "right":
                   pygame.Rect.__init__(self, bot.x + Bot_Width, bot.y + Tile_Size/2, Bullet_Width, Bullet_Height)
                   self.velocity_x = Bullet_Velocity_X
               self.velocity_y = velocity_y
               self.image = bullet_image
               self.used = False
       def __init__(self, x, y):
           pygame.Rect.__init__(self, x, y, Bot_Width, Bot_Height)
           self.image = bot_image_left
           self.velocity_y = 0
           self.direction = "left"
           self.jumping = False
           self.health = 2
           self.bullets = []
           self.shooting = False
           self.last_fired = pygame.time.get_ticks()
           self.protected = False

       def update_image(self):
           if self.direction == "right":
               if self.protected:
                    self.image = bot_image
               else:
                self.image = bot_image_right
           elif self.direction == "left":
               if self.protected:
                    self.image = bot_image
               else:
                self.image = bot_image_left
           

       def set_shooting(self):
            if abs(self.x - player.x) <= Tile_Size*4:
                self.protected = False
                
                now = pygame.time.get_ticks()
                if now - self.last_fired > 1000:
                    self.last_fired = now
                    self.bullets.append(Bot.Bullet(self, 0))
            else:
                self.protected = True
class Mobile(pygame.Rect):
       class Bullet(pygame.Rect):
           def __init__(self, bot, velocity_y):
               if bot.direction == "left":
                   pygame.Rect.__init__(self, bot.x, bot.y + Tile_Size/2, Bullet_Width, Bullet_Height)
                   self.velocity_x = -Bullet_Velocity_X
               elif bot.direction == "right":
                   pygame.Rect.__init__(self, bot.x + Bot_Width, bot.y + Tile_Size/2, Bullet_Width, Bullet_Height)
                   self.velocity_x = Bullet_Velocity_X
               self.velocity_y = velocity_y
               self.image = bullet_image
               self.used = False
       def __init__(self, x, y):
           pygame.Rect.__init__(self, x, y, Bot_Width, Bot_Height)
           self.image = bot_image_right
           self.velocity_x = Bot_Velocity_x
           self.velocity_y = Bot_Velocity_y
           self.start_x = x
           self.start_y = y
           self.max_range_x = Tile_Size * 4
           self.max_range_y = Tile_Size
           self.direction = "right"
           self.jumping = False
           self.health = 3
           self.bullets = []
           self.shooting = False
           self.last_fired = pygame.time.get_ticks()

       def update_image(self):
                   if self.direction == "right":
                       self.image = bot_image_right
                   elif self.direction == "left":
                        self.image = bot_image_left

       def set_shooting(self):
            if abs(self.x - player.x) <= Tile_Size*4:
                self.protected = False
                
                now = pygame.time.get_ticks()
                if now - self.last_fired > 1000:
                    self.last_fired = now
                    self.bullets.append(Bot.Bullet(self, 0))
            else:
                self.protected = True

class Tile(pygame.Rect):
    def __init__(self, x, y, image):
        pygame.Rect.__init__(self, x, y, Tile_Size, Tile_Size)
        self.image = image

class Powerup(pygame.Rect):
    def __init__(self, x, y, image):
        pygame.Rect.__init__(self, x, y, image.get_width(), image.get_height())
        self.image = image
        self.velocity_y = Powerup_Velocity_Y
        self.jumping = False
        self.used = False

def create_map():
    for row in range(len(Game_Map)):
        for column in range(len(Game_Map[row])):
            map_code = Game_Map[row][column]
            x = column * Tile_Size
            y = row * Tile_Size
            if map_code == 0:
                continue
            elif map_code == 1:
                tiles.append(Tile(x, y, floor_tile_image))
            elif map_code == 2:
                tiles.append(Tile(x, y, ground_tile_image))
            elif map_code == 3:
                background_tiles.append(Tile(x, y, grass_tile_image))
            elif map_code == 4:
                spikes.append(Tile(x, y, bot_spike_image))

            elif map_code == 5:
                bots.append(Bot(x, y,))
            elif map_code == 6:
                mobiles.append(Mobile(x, y))

def check_tile_collision(character):
    for tile in tiles:
        if character.colliderect(tile):
            return tile
    return None

def check_tile_collision_x(character):
    tile = check_tile_collision(character)
    if tile is not None:
        if character.velocity_x < 0:
            character.x = tile.x + tile.height
        elif character.velocity_x > 0:
            character.x = tile.x - character.width
        character.velocity_x = 0

def check_tile_collision_y(character):
    tile = check_tile_collision(character)
    if tile is not None:
        if character.velocity_y < 0:
            character.y = tile.y + tile.height
        elif character.velocity_y > 0:
            character.y = tile.y - character.height
            character.jumping = False
        character.velocity_y = 0

def move_player_x(velocity_x):
    move_map_x(velocity_x)
    tile = check_tile_collision(player)
    if tile is not None:
        move_map_x(-velocity_x)

def move_map_x(velocity_x):
    for tile in tiles:
        tile.x += velocity_x

    for background_tile in background_tiles:
        background_tile.x += velocity_x

    for bot in bots:
        bot.x += velocity_x
        for bullet in bot.bullets:
            bullet.x += velocity_x
    for bullet in bot_bullets:
                bullet.x += velocity_x
    for powerup in powerups:
        powerup.x += velocity_x
    
    for spike in spikes:
        spike.x += velocity_x

    for mobile in mobiles:
        mobile.start_x += velocity_x
        mobile.x += velocity_x
        

def move():
    global powerups
    global bots
    global mobiles
    global bot_bullets
    global end_game
    
    check_tile_collision_x(player)

    player.velocity_y += Gravity
    player.y += player.velocity_y

    check_tile_collision_y(player)
    for spike in spikes:
        if player.colliderect(spike):
            player.health = 0

    for paintball in player.paintballs:
        paintball.x += paintball.velocity_x
        for bot in bots:
            if bot.health > 0 and not paintball.used and paintball.colliderect(bot):
                paintball.used = True
                if not bot.protected:
                 bot.health -= 1
                 if bot.health <= 0:
                     drop_powerup(bot)
                     bot_bullets += bot.bullets
                     player.kills += 1
        for mobile in mobiles:
            if mobile.health > 0 and not paintball.used and paintball.colliderect(mobile):
                paintball.used = True
                mobile.health -= 1

            if mobile.health <= 0:
                drop_powerup(mobile)
                player.kills += 1
    

    player.paintballs = [paintball for paintball in player.paintballs if not paintball.used and paintball.x + paintball.width > 0 and paintball.x < Game_Width]
    bots = [bot for bot in bots if bot.health > 0]
    mobiles = [mobile for mobile in mobiles if mobile.health > 0]
    for bot in bots:
        if player.x < bot.x:
            bot.direction = "left"
        else:
            bot.direction = "right"
        
        bot.velocity_y += Gravity
        bot.y += bot.velocity_y
        check_tile_collision_y(bot)

        if not player.invincibility and player.colliderect(bot):
            player.health -= 1
            player.set_invincible()

        bot.set_shooting()
        for bullet in bot.bullets:
                bullet.x += bullet.velocity_x
                bullet.y += bullet.velocity_y
                if not player.invincibility and player.colliderect(bullet):
                    player.health -= 2
                    bullet.used = True
                    player.set_invincible()
        
                bot.bullets = [bullet for bullet in bot.bullets if not bullet.used and bullet.x + bullet.width > 0 and bullet.x < Game_Width]
         
    for bullet in bot_bullets:
        bullet.x += bullet.velocity_x
        bullet.y += bullet.velocity_y
        if not player.invincibility and player.colliderect(bullet):
            player.health -= 2
            bullet.used = True
            player.set_invincible()

    bot_bullets = [bullet for bullet in bot_bullets if not bullet.used and bullet.x + bullet.width > 0 and bullet.x < Game_Width]
    for spike in spikes:
        if player.colliderect(spike):
            player.health = 0

    for mobile in mobiles:
        if abs(mobile.x + mobile.velocity_x - mobile.start_x) >= mobile.max_range_x:
            mobile.velocity_x *= -1
            if mobile.velocity_x < 0:
                mobile.direction = "left"
            elif mobile.velocity_x > 0:
                mobile.direction = "right"
        else:
            mobile.x += mobile.velocity_x

        if abs(mobile.y + mobile.velocity_y - mobile.start_y) >= mobile.max_range_y:
            mobile.velocity_y *= -1
        else:
            mobile.y += mobile.velocity_y
        if not player.invincibility and player.colliderect(mobile):
            player.health -= 1
            player.set_invincible()

    for powerup in powerups:
        powerup.velocity_y += Gravity
        powerup.y += powerup.velocity_y
        check_tile_collision_y(powerup)
        if player.colliderect(powerup):
            powerup.used = True
            if powerup.image == double_heart_image:
                player.health = min(player.health + 2, player.full_health)
            elif powerup.image == big_heart_image:
                player.health = min(player.health + 8, player.full_health)
   
    powerups = [powerup for powerup in powerups if not powerup.used]
    
    if player.health <= 0 or player.y > Game_Length:
        end_game = True
    
    
def drop_powerup(character):
    random_number = random.randint(1, 100)
    if 0 < random_number <= 15:
        powerups.append(Powerup(character.x, character.y, big_heart_image))
    elif 20 < random_number <= 60:
        powerups.append(Powerup(character.x, character.y, double_heart_image))

def reset():
    global player
    global bots
    global bot_bullets
    global tiles
    global background_tiles
    global powerups
    global spikes
    global mobiles
    global mobile_bullets
    global end_game

    player = Player()
    #bot = Bot(player.x + Tile_Size*3, Tile_Size*6)
    bots = []
    bot_bullets = []
    tiles = []
    background_tiles = []
    powerups = []
    spikes = []
    mobiles = []
    mobile_bullets = []
    create_map()
    end_game = False

def draw():
    window.fill("#4d8ebf")
    window.blit(background_image, (0, 80))

    for tile in tiles:
        window.blit(tile.image, tile)
    for spike in spikes:
        window.blit(bot_spike_image, spike)

    player.update_image()
    window.blit(player.image, player)

    for paintball in player.paintballs:
        window.blit(paintball.image, paintball)

    for bot in bots:
        bot.update_image()
        window.blit(bot.image, bot)
        for bullet in bot.bullets:
            window.blit(bullet.image, bullet)
    for bullet in bot_bullets:
        window.blit(bullet.image, bullet)
    for mobile in mobiles:
        mobile.update_image()
        window.blit(mobile.image, mobile)

    for powerup in powerups:
        window.blit(powerup.image, powerup)

    for background_tile in background_tiles:
        window.blit(background_tile.image, background_tile)

    pygame.draw.rect(window, "#e37bd3", (Tile_Size, Tile_Size, 10 * player.full_health, 10))
    pygame.draw.rect(window, "#b47be3", (Tile_Size, Tile_Size, 10 * player.health, 10))

    text_kills = str(player.kills)
    text_surface = game_font.render(text_kills, True, "white")
    window.blit(text_surface, (Tile_Size, Tile_Size*1.5))

    if end_game:
        text_surface = game_font.render("Uh Oh:", True, "white")
        window.blit(text_surface, (Game_Width/2.3, Game_Length/2.5))
        text_surface = game_font.render("Press [r] to restart", True, "white")
        window.blit(text_surface, (Game_Width/3.2, Game_Length/2.2))

player = Player()
#bot = Bot(player.x + Tile_Size*3, Tile_Size*6)
bots = []
bot_bullets = []
tiles = []
background_tiles = []
powerups = []
spikes = []
mobiles = []
mobile_bullets = []
create_map()

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            exit()

        if event.type == Invincible_End:
            player.invincibility = False
        elif event.type == Shooting_End:
            player.shooting = False

    keys = pygame.key.get_pressed()
    if (keys[pygame.K_UP] or keys[pygame.K_w]) and not player.jumping:
         player.velocity_y = Player_Velocity_Y
         player.jumping = True

    if keys[pygame.K_LEFT] or keys[pygame.K_a] or keys[pygame.K_RIGHT] or keys[pygame.K_d]:
        player.walking = True
    else:
        player.walking = False

    if (keys[pygame.K_LEFT] or keys[pygame.K_a]) and player.x - Player_Distance >= -13:
        move_player_x(Player_Velocity_X)
        player.direction = "left"

    if (keys[pygame.K_RIGHT] or keys[pygame.K_d]) and player.x + Player_Distance + Player_Width <= Game_Width + 14:
        player.direction = "right"
        move_player_x(-Player_Velocity_X)

    if (keys[pygame.K_SPACE] or keys[pygame.K_RETURN]):
        player.set_shooting()

    if(keys[pygame.K_r]) and end_game:
        reset()

    if not end_game:
        move()
        draw()
        pygame.display.update()
        clock.tick(60)

    