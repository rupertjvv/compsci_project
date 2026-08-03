"""
game_state.py - Main game loop and controller for Cosmic Conquistadors.

This class acts as the manager for essentially everything in the game:
 - state (title, playing, level_up, game_over)
 - updating all game objects each frame
 - drawing things on screen
 - handling keyboard input

Author: Rupert

Changes made: [Rupert]
 - dark navy background,cyan stars added to background
 - COSMIC title made larger with shadow, CONQUISTADORS underneath it in a smaller font size
 - alien colours changed to violet, cyan and blue
 - shield colours updated to yellow, orange and dark red
 - help popup restyled to match the title screen
 - hud updated, score top left, high score top right, level bottom left, lives as squares bottom right

 Changes made: [Jandre]
 - Fixed caps lock issue with input, now converts all input to lowercase

"""

import math
import random
import sys
import stddraw  # type: ignore
# import winsound
from shooter import Shooter
from enemy_formation import EnemyFormation
from missile import Missile
from shields import Shield
from constants import (
    CANVAS_WIDTH, CANVAS_HEIGHT, FPS_DELAY,
    STARTING_LIVES, GAME_OVER_DELAY, LEVEL_UP_DELAY,
    NUM_STARS, NUM_SHIELDS, SHIELD_Y,
    SHOOTER_RADIUS, BOMB_RADIUS)


class GameState:

    # Rupert - Created function, canvas setup, initialises game state variables
    # Jandre - Added menu music state variable to manage looping main menu music
    def __init__(self):
        
        #initialises canvas and its scale domain
        stddraw.setCanvasSize(CANVAS_WIDTH, CANVAS_HEIGHT)
        stddraw.setXscale(0, 1)
        stddraw.setYscale(0, 1)

        # game state: "title", "playing", "level_up", "game_over"
        self.state = "title" # the first state is the title screen
        self.score = 0
        self.high_score = 0
        self.lives = STARTING_LIVES
        self.level = 1

        # Objects for game state
        self.shooter = Shooter()
        self.enemies = EnemyFormation(1) # level 1 on startup, increases each time next_level() is called
        self.missiles = []
        self.bombs = []
        self.shields = self.create_shields()

        # visual / timing
        self.stars = self.create_stars()
        self.game_over_timer = 0
        self.level_up_timer = 0
        self.show_help = False
        self.frame = 0
        self.menu_music_playing = False
        # Jandre - offset used to scroll stars across the screen each frame
        self.star_scroll_offset = 0.0

    # Rupert - Created function, generates random star positions for the background
    def create_stars(self):
        stars = []
        for i in range(NUM_STARS):
            x = random.random()
            y = random.random() * 0.6 + 0.35    # keep stars in upper part of screen
            brightness = random.random()          # This is done for variety
            new_star = (x, y, brightness)
            stars.append(new_star)
        return stars

    # Rupert - Created function, spaces shields evenly across the screen
    def create_shields(self):
        shields = []
        spacing = 1.0 / (NUM_SHIELDS + 1) # since we are counting gaps between shields (always one extra than number of shields)
        for i in range(NUM_SHIELDS):
            x = spacing * (i + 1) # starts at 1 and not at 0
            new_shield = Shield(x, SHIELD_Y)
            shields.append(new_shield)
        return shields

    # Rupert - Created function, main game loop that runs until the user quits with x
    #Jandre - added main menu music that loops while on the title screen and stops when the game starts. Added music to help menu.
    #Jandre - added animated scrolling stars background

    def run(self):

        while True:
            self.handle_input()

            # Jandre - advance the scroll offset on title and help screens, reset it during gameplay
            if self.state == "title" or (self.state == "playing" and self.show_help == True):
                self.star_scroll_offset += 0.001
                if self.star_scroll_offset >= 1.0:
                    self.star_scroll_offset = 0.0
            else:
                self.star_scroll_offset = 0.0

            # Manage main menu music
            if self.state == "title" or (self.state == "playing" and self.show_help == True):
                if not self.menu_music_playing:
                    # winsound.PlaySound("AudioFiles/MainMenu.wav", winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_LOOP | winsound.SND_NODEFAULT)
                    self.menu_music_playing = True
            else:
                if self.menu_music_playing:
                    # winsound.PlaySound(None, winsound.SND_ASYNC)
                    self.menu_music_playing = False

            if self.state == "title":
                self.draw_title()

            elif self.state == "playing":
                if self.show_help == False:
                    self.update_playing()
                self.draw_playing()
                if self.show_help == True:
                    self.draw_help()

            elif self.state == "level_up":
                self.update_level_up()
                self.draw_playing()
                self.draw_level_up_overlay()

            elif self.state == "game_over":
                self.update_game_over()
                self.draw_game_over()

            stddraw.show(FPS_DELAY)
            self.frame = self.frame + 1

    # Rupert - Created function, reads the pending key stroke and decides what to do based on current game state
    #Jandre fixed capslock issue
    def handle_input(self):
        while stddraw.hasNextKeyTyped():
            key = stddraw.nextKeyTyped().lower()

            # quit needs to work from any state (therefore checked first)
            if key == 'x':
                sys.exit()

            # Now we check for current game state
            if self.state == "title":
                self.handle_title_input(key)
            elif self.state == "playing":
                self.handle_playing_input(key)
            # level_up and game_over ignore input (they have their own auto-timing)

    # Rupert - Created function, handles key presses on the title screen
    def handle_title_input(self, key):
        if key == ' ':
            self.start_game()

    # Rupert - Created function, handles movement, rotation and shooting during gameplay
    # Jandre - Updated to add sound effects.
    def handle_playing_input(self, key):

        # Check for help screen overlay (press once to open and again to close)
        if key == 'h':
            if self.show_help == True:
                self.show_help = False
            else:
                self.show_help = True
            return

        # ignore game keys while help is open
        if self.show_help == True:
            return

        # movement
        if key == 'a':
            self.shooter.move_left()
        elif key == 'd':
            self.shooter.move_right()
        elif key == 's':
            self.shooter.stop_moving()
        # turret rotation
        elif key == 'q':
            self.shooter.rotate_left()
        elif key == 'e':
            self.shooter.rotate_right()
        elif key == 'w':
            self.shooter.stop_rotating()

        # shooting
        elif key == ' ':
            if self.shooter.can_shoot():
                """
                (old version)
                result = self.shooter.shoot()
                tip_x = result[0]
                tip_y = result[1]
                angle = result[2]
                """
                tip_x, tip_y, angle = self.shooter.shoot()  # tuple variable (new version)
                new_missile = Missile(tip_x, tip_y, angle)
                self.missiles.append(new_missile)
                # winsound.PlaySound("AudioFiles/TurretLaser.wav", winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT)


    # Rupert - Created function, resets everything and starts a new game from level 1
    #Jandre - added main menu music stop

    def start_game(self):
        # Stop main menu music
        if self.menu_music_playing:
            # winsound.PlaySound(None, winsound.SND_ASYNC)
            self.menu_music_playing = False
        
        # sets all the variables for a new game
        self.state = "playing"
        self.score = 0
        self.lives = STARTING_LIVES
        self.level = 1
        self.shooter = Shooter()
        self.enemies = EnemyFormation(self.level)
        self.missiles = []
        self.bombs = []
        self.shields = self.create_shields()
        self.show_help = False

    # Rupert - Created function, increases level and resets the enemies , projectiles and shields
    def next_level(self):
        self.level = self.level + 1
        self.enemies = EnemyFormation(self.level)
        self.missiles = []
        self.bombs = []
        self.shields = self.create_shields()
        self.shooter.reset_position()
        self.state = "playing"

    # Rupert - Created function, removes a life and ends the game if none are left
    def lose_life(self):

        # reduce life
        self.lives = self.lives - 1

        if self.lives <= 0:
            self.game_over()
        else:
            # keep going with remaining lives
            self.shooter.reset_position()
            self.missiles = []
            self.bombs = []

    # Rupert - Created function, switches to game over state
    # Rupert - added updating high score

    def game_over(self):
        self.state = "game_over"
        self.game_over_timer = GAME_OVER_DELAY # time it takes for new game to start

        # update high score if beaten
        if self.score > self.high_score:
            self.high_score = self.score

    # Rupert - Created function, updates all game objects and checks every type of collision
    #Jandre - added sound effect for when an enemy is hit by a missile.    
    def update_playing(self):
        # update pos
        self.shooter.update() # [shooter update() - moves shooter, rotates shooter, recharges shooter]
        self.enemies.update() # [enemy update() - counts alive, checks wall collision, moves formation, uodates enemy (individual)]

        for missile in self.missiles:
            missile.update() # [missile update() - moves missile along vx/vy trajectory]
        for bomb in self.bombs:
            bomb.update() # [bomb update() - moves bomb straight down each frame (at BOMB_SPEED)]

        # removes missiles that have gone off screen
        active_missiles = []
        for missile in self.missiles:
            if missile.is_active() == True:
                active_missiles.append(missile)
        self.missiles = active_missiles

        # removes bombs that have gone off screen
        active_bombs = []
        for bomb in self.bombs:
            if bomb.is_active() == True:
                active_bombs.append(bomb)
        self.bombs = active_bombs

        # enemies drop bombs each frame
        new_bombs = self.enemies.get_bombs()
        for bomb in new_bombs:
            self.bombs.append(bomb)

        # missile hits enemy
        for missile in self.missiles:
            if missile.is_active() == True:
                hit_score = self.enemies.check_missile_hit(missile)
                if hit_score > 0:
                    self.score = self.score + hit_score
                    missile.deactivate()
                    #winsound.PlaySound("AudioFiles/EnemyDestroy.wav", winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT)

        """
        Rupert - Shield collision
        - We only check shields that are not yet destroyed
        - For each intact shield we check every active missile and bomb against it
        - If a projectile centre lands inside the shield it gets deactivated and
          the shield loses one hit point
        - We clean up deactivated projectiles after so the lists stay neat and tidy :)
        """
        for shield in self.shields:
            if shield.is_destroyed() == False:

                for missile in self.missiles:
                    if missile.is_active() == True:
                        if shield.check_hit(missile.get_x(), missile.get_y()) == True:
                            missile.deactivate()
                            shield.hit()

                for bomb in self.bombs:
                    if bomb.is_active() == True:
                        if shield.check_hit(bomb.get_x(), bomb.get_y()) == True:
                            bomb.deactivate()
                            shield.hit()

        # clean up anything deactivated by shield collision (all bombs and missiles that hit the shield)
        active_missiles = []
        for missile in self.missiles:
            if missile.is_active() == True:
                active_missiles.append(missile)
        self.missiles = active_missiles

        active_bombs = []
        for bomb in self.bombs:
            if bomb.is_active() == True:
                active_bombs.append(bomb)
        self.bombs = active_bombs

        """
        Rupert - Bomb hits shooter
        - We use Pythagoras to get the straight-line distance between the bomb
          and shooter centres
        - If that distance is less than the two radiusses added together they are overlapping
        - We call lose_life() and return immediately so we stop checking that frame

        Jandre - added sound effects for when the shooter is hit by a bomb or levelup. Changed to play turret destroy sound if player has lives left and game over sound if they lose their last life
        """
        for bomb in self.bombs:
            if bomb.is_active() == True:
                horizontal_gap = bomb.get_x() - self.shooter.get_x()
                vertical_gap = bomb.get_y() - self.shooter.get_y()
                # distance formula
                distance = math.sqrt(horizontal_gap * horizontal_gap + vertical_gap * vertical_gap)
                if distance < SHOOTER_RADIUS + BOMB_RADIUS:
                    if self.lives > 1:
                        # winsound.PlaySound("AudioFiles/TurretDestroy.wav", winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT)
                        pass
                    else:
                        # winsound.PlaySound("AudioFiles/GameOver.wav", winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT)
                        pass
                    self.lose_life()
                    return

        # enemy touches shooter
        if self.enemies.touches_shooter(self.shooter) == True:
            if self.lives > 1:
                # winsound.PlaySound("AudioFiles/TurretDestroy.wav", winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT)
                pass
            else:
                # winsound.PlaySound("AudioFiles/GameOver.wav", winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT)
                pass
            self.game_over()
            return

        # enemy reaches the ground
        if self.enemies.reached_ground() == True:
            self.game_over()
            return

        # all enemies dead, advance to next level
        if self.enemies.all_dead() == True:
            self.state = "level_up"
            self.level_up_timer = LEVEL_UP_DELAY
            # winsound.PlaySound("AudioFiles/LevelUp.wav", winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT)

    # Rupert - Created function, counts down the level up timer before advancing
    def update_level_up(self):
        self.level_up_timer = self.level_up_timer - 1
        if self.level_up_timer <= 0:
            self.next_level()

    # Rupert - Created function, counts down the game over timer then returns to title
    # Rupert - Fixed to call start_game() directly so the game auto-restarts without needing player input
    def update_game_over(self):
        self.game_over_timer = self.game_over_timer - 1
        if self.game_over_timer <= 0:
            self.start_game()

    # Rupert - Created function, draws all background stars with different sizes and colours based on brightness
    # Rupert - Updated to add 4 brightness levels and some tinted stars to make the background look more "space like"
    # Jandre - Added animated scrolling effect for main menu
    def draw_stars(self):
        for star in self.stars:
            x = star[0]
            y = star[1]
            brightness = star[2]
            
            # Jandre - shift each star left by the offset and wrap it around when it goes off screen
            scrolled_x = x - self.star_scroll_offset
            if scrolled_x < 0:
                scrolled_x += 1.0
            
            # brightest stars are white, medium ones get a cyan tint, dimmer ones turn gray
            if brightness > 0.85:
                stddraw.setPenColor(stddraw.color.WHITE)
                stddraw.setPenRadius(0.002)
            elif brightness > 0.65:
                stddraw.setPenColor(stddraw.color.CYAN)
                stddraw.setPenRadius(0.0015)
            elif brightness > 0.35:
                stddraw.setPenColor(stddraw.color.GRAY)
                stddraw.setPenRadius(0.001)
            else:
                stddraw.setPenColor(stddraw.color.DARK_GRAY)
                stddraw.setPenRadius(0.0005)
            stddraw.point(scrolled_x, y)


    # Rupert - Created function, draws score at top centre and level and lives at the bottom
    # Rupert - Updated layout, score top centre, level bottom left, lives as small yellow squares bottom right
    # Rupert - High score added to top right of screen to show the player his/her best run during the gaming session
    def draw_hud(self):

        # score at top left, enemies start at 0.85 so 0.96  (no overlap)
        stddraw.setPenColor(stddraw.color.YELLOW)
        stddraw.setFontSize(20)
        stddraw.text(0.16, 0.962, "SCORE  " + str(self.score))

        # high score at top right in yellow to match the score display
        stddraw.setPenColor(stddraw.color.YELLOW)
        stddraw.setFontSize(20)
        stddraw.text(0.84, 0.962, "HIGH SCORE  " + str(self.high_score))

        # level bottom left
        stddraw.setPenColor(stddraw.color.WHITE)
        stddraw.setFontSize(13)
        stddraw.text(0.08, 0.02, "LEVEL  " + str(self.level))

        # lives label bottom right
        stddraw.setPenColor(stddraw.color.WHITE)
        stddraw.setFontSize(13)
        stddraw.text(0.78, 0.02, "LIVES")

        # Rupert - draw each life as a small yellow square instead of a circle (updated)
        for i in range(self.lives):
            life_x = 0.86 + (i * 0.04)
            stddraw.setPenColor(stddraw.color.YELLOW)
            stddraw.filledRectangle(life_x - 0.008, 0.010, 0.016, 0.016)

    # Rupert - Created function, draws the title screen with controls
    # Rupert - Updated title screen visuals, new colours and layout
    def draw_title(self):

        # changed from plain black to dark navy just for aesthetics
        stddraw.clear(stddraw.color.Color(5, 5, 20))
        self.draw_stars()

        # Rupert - draw COSMIC shadow first, shifted slightly so the real text looks raised (updated)
        stddraw.setPenColor(stddraw.color.DARK_GRAY)
        stddraw.setFontSize(72)
        stddraw.text(0.503, 0.908, "COSMIC")

        # Rupert - now draw COSMIC on top in yellow - big and dominant like a proper game title (updated)
        stddraw.setPenColor(stddraw.color.YELLOW)
        stddraw.setFontSize(72)
        stddraw.text(0.5, 0.91, "COSMIC")

        # Rupert - CONQUISTADORS much smaller underneath, like a subtitle (updated)
        stddraw.setPenColor(stddraw.color.YELLOW)
        stddraw.setFontSize(12)
        stddraw.text(0.5, 0.85, "C O N Q U I S T A D O R S")

        # thin line to separate the title from the rest of the screen
        stddraw.setPenColor(stddraw.color.GRAY)
        stddraw.setPenRadius(0.001)
        stddraw.line(0.28, 0.82, 0.72, 0.82)

        # score guide with each row coloured to match its enemies
        stddraw.setFontSize(12)
        stddraw.setPenColor(stddraw.color.LIGHT_GRAY)
        stddraw.text(0.5, 0.73, "ALIENS ARE WORTH:")
        stddraw.setPenColor(stddraw.color.VIOLET)
        stddraw.text(0.5, 0.68, "VIOLET  30 PTS")
        stddraw.setPenColor(stddraw.color.CYAN)
        stddraw.text(0.5, 0.63, "CYAN  20 PTS")
        stddraw.setPenColor(stddraw.color.BOOK_LIGHT_BLUE)
        stddraw.text(0.5, 0.58, "BLUE  10 PTS")

        # outline only box centred on screen, width 0.76 so left edge = 0.5 - 0.38 = 0.12
        # Rupert - made border more visible and properly centred
        stddraw.setPenColor(stddraw.color.GRAY)
        stddraw.setPenRadius(0.001)
        stddraw.rectangle(0.12, 0.34, 0.76, 0.14)

        # controls text inside the box, kept small and gray
        # Rupert - added W to stop aiming and S to stop moving so players know all movement controls (note the stop_moving() function was implemeted by Jandre)
        stddraw.setPenColor(stddraw.color.GRAY)
        stddraw.setFontSize(12)
        stddraw.text(0.5, 0.45, "MOVE  A / D       AIM  Q / E       SHOOT  SPACE")
        stddraw.text(0.5, 0.39, "STOP MOVE  S      STOP AIM  W      H  FOR HELP      X  TO QUIT")

        # prompt fades between yellow and orange to match the title colour scheme
        if self.frame % 50 < 30:
            stddraw.setPenColor(stddraw.color.YELLOW)
            stddraw.setFontSize(18)
            stddraw.text(0.5, 0.15, "[  PRESS SPACE TO PLAY  ]")
        else:
            stddraw.setPenColor(stddraw.color.ORANGE)
            stddraw.setFontSize(18)
            stddraw.text(0.5, 0.15, "[  PRESS SPACE TO PLAY  ]")

    # Rupert - Created function, draws all game objects in the correct order
    # Rupert - Updated background colour to match the title screen
    def draw_playing(self):
        stddraw.clear(stddraw.color.Color(5, 5, 20))
        self.draw_stars()

        # shields
        for shield in self.shields:
            shield.draw()

        # enemies - alien face and design is done in enemy.py draw()
        self.enemies.draw()

        # bombs
        for bomb in self.bombs:
            bomb.draw()

        # missiles
        for missile in self.missiles:
            missile.draw()

        # shooter - the body and turret design is done in shooter.py draw()
        self.shooter.draw()

        # hud
        self.draw_hud()

    # Rupert - Created function, draws a help popup screen, lists controls
    # Rupert - Updated to match the title screen style more (was too simple)
    def draw_help(self):
        # dark navy background box to match the rest of the game (and title screen)
        stddraw.setPenColor(stddraw.color.Color(5, 5, 20))
        stddraw.filledRectangle(0.12, 0.22, 0.76, 0.52)

        # subtle gray border like the controls box on the title screen
        stddraw.setPenColor(stddraw.color.GRAY)
        stddraw.setPenRadius(0.001)
        stddraw.rectangle(0.12, 0.22, 0.76, 0.52)

        # title in yellow to match theme
        stddraw.setPenColor(stddraw.color.YELLOW)
        stddraw.setFontSize(22)
        stddraw.text(0.5, 0.68, "CONTROLS")

        # thin divider (under title)
        stddraw.setPenColor(stddraw.color.GRAY)
        stddraw.setPenRadius(0.001)
        stddraw.line(0.28, 0.65, 0.72, 0.65)

        # controls listed the same way as the title screen
        # Rupert - added W to stop aiming and S to stop moving so players know all movement controls (note the stop_moving() function was implemeted by Jandre)
        stddraw.setPenColor(stddraw.color.LIGHT_GRAY)
        stddraw.setFontSize(12)
        stddraw.text(0.5, 0.59, "MOVE  A / D       AIM  Q / E       SHOOT  SPACE")
        stddraw.text(0.5, 0.53, "STOP MOVE  S      STOP AIM  W      X  TO QUIT")

        # score values coloured matching the corresponding alien to the score itself
        stddraw.setFontSize(12)
        stddraw.setPenColor(stddraw.color.VIOLET)
        stddraw.text(0.5, 0.45, "VIOLET  30 PTS")
        stddraw.setPenColor(stddraw.color.CYAN)
        stddraw.text(0.5, 0.40, "CYAN  20 PTS")
        stddraw.setPenColor(stddraw.color.BOOK_LIGHT_BLUE)
        stddraw.text(0.5, 0.35, "BLUE  10 PTS")

        # goal reminder (kinda obvious but cool)
        stddraw.setPenColor(stddraw.color.WHITE)
        stddraw.setFontSize(12)
        stddraw.text(0.5, 0.28, "DESTROY ALL ENEMIES BEFORE THEY REACH THE GROUND!")

        # resume prompt in yellow/ orange to match the overall aesthetic of the title screen and game
        if self.frame % 50 < 30:
            stddraw.setPenColor(stddraw.color.YELLOW)
        else:
            stddraw.setPenColor(stddraw.color.ORANGE)
        stddraw.setFontSize(13)
        stddraw.text(0.5, 0.25, "[  H  TO RESUME  ]")

    # Rupert - Created function, draws the level complete message over the current game screen/ session
    def draw_level_up_overlay(self):
        stddraw.setPenColor(stddraw.color.YELLOW)
        stddraw.setFontSize(30)
        stddraw.text(0.5, 0.5, "LEVEL " + str(self.level) + " COMPLETE!")

    # Rupert - Created function, draws the game over screen
    # Rupert - Updated to be more minimal/clean looking
    # Rupert - Updated to show game over screen with score and high score
    def draw_game_over(self):

        # signature navy colour scheme
        stddraw.clear(stddraw.color.Color(5, 5, 20))
        self.draw_stars()

        # shadow drawn first same as the title screen
        stddraw.setPenColor(stddraw.color.DARK_GRAY)
        stddraw.setFontSize(58)
        stddraw.text(0.503, 0.608, "GAME OVER")

        # main text in yellow to match the theme
        stddraw.setPenColor(stddraw.color.YELLOW)
        stddraw.setFontSize(58)
        stddraw.text(0.5, 0.61, "GAME OVER")

        # Rupert - show score and high score on the game over screen
        stddraw.setPenColor(stddraw.color.GRAY)
        stddraw.setFontSize(14)
        stddraw.text(0.5, 0.49, "SCORE  " + str(self.score))
        stddraw.setPenColor(stddraw.color.YELLOW)
        stddraw.text(0.5, 0.43, "HIGH SCORE  " + str(self.high_score))
