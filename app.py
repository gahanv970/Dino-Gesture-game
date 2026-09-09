import cv2
import numpy as np
import random
import time
import os
import pygame
from cvzone.HandTrackingModule import HandDetector

from dino import Dino
from cactus import Cactus
from bird import Bird
from environment import Environment

# -----------------------------------------------------------------
# 1. AUDIO & SOUND INITIALIZATION
# -----------------------------------------------------------------
pygame.mixer.init()
sound_dir = os.path.join(os.path.dirname(__file__), "sounds")

jump_sound = pygame.mixer.Sound(os.path.join(sound_dir, "jump.mp3"))
bird_sound = pygame.mixer.Sound(os.path.join(sound_dir, "bird.mp3"))
hit_sound = pygame.mixer.Sound(os.path.join(sound_dir, "hit.mp3"))

# Prepare background music at 40% volume (Does NOT start playing during tutorial)
pygame.mixer.music.load(os.path.join(sound_dir, "backtune.mp3"))
pygame.mixer.music.set_volume(0.4)

bird_channel = None

# -----------------------------------------------------------------
# 2. WEBCAM & FULLSCREEN SETUP
# -----------------------------------------------------------------
cap = cv2.VideoCapture(0)
CAM_W, CAM_H = 640, 480
cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAM_W)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAM_H)

detector = HandDetector(detectionCon=0.7, maxHands=1)

GAME_W, GAME_H = 1000, 500
GROUND_Y = 380

# Configure True Fullscreen Window
cv2.namedWindow("Dino Gesture Game", cv2.WINDOW_NORMAL)
cv2.setWindowProperty("Dino Gesture Game", cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)

# UI Quit Button Setup (Top-Right Corner)
QUIT_BTN_X1, QUIT_BTN_Y1 = GAME_W - 110, 15
QUIT_BTN_X2, QUIT_BTN_Y2 = GAME_W - 20, 50
quit_clicked = False

def mouse_callback(event, x, y, flags, param):
    global quit_clicked
    if event == cv2.EVENT_LBUTTONDOWN:
        if QUIT_BTN_X1 <= x <= QUIT_BTN_X2 and QUIT_BTN_Y1 <= y <= QUIT_BTN_Y2:
            quit_clicked = True

cv2.setMouseCallback("Dino Gesture Game", mouse_callback)

JUMP_THRESHOLD = int(CAM_H * 0.35)
CROUCH_THRESHOLD = int(CAM_H * 0.65)

# -----------------------------------------------------------------
# 3. GAME STATE & VARIABLES
# -----------------------------------------------------------------
dino = Dino(x=100, ground_y=GROUND_Y)
env = Environment(GAME_W, GAME_H, GROUND_Y)
obstacles = []

last_spawn_time = time.time()
score = 0
game_over = False
show_tutorial = True
tutorial_start_time = None
REQUIRED_HOLD_TIME = 2.0

base_speed = 10
current_speed = base_speed
anim_counter = 0

def spawn_obstacle():
    obs_type = random.choice(['cactus', 'bird'])
    if obs_type == 'cactus':
        w, h = random.choice([(35, 60), (45, 75)])
        obstacles.append(Cactus(GAME_W + 20, GROUND_Y, w, h))
    else:
        y = GROUND_Y - dino.h_normal - 15
        obstacles.append(Bird(GAME_W + 20, y))

def reset_game():
    global dino, obstacles, score, game_over, current_speed
    dino = Dino(x=100, ground_y=GROUND_Y)
    obstacles.clear()
    score = 0
    current_speed = base_speed
    game_over = False

def draw_quit_button(img):
    """Draws Quit Button and Exit Key instructions on screen"""
    cv2.putText(img, "PRESS 'Q' TO QUIT", (20, 30), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (180, 180, 180), 2)

    cv2.rectangle(img, (QUIT_BTN_X1, QUIT_BTN_Y1), (QUIT_BTN_X2, QUIT_BTN_Y2), (50, 50, 220), cv2.FILLED)
    cv2.rectangle(img, (QUIT_BTN_X1, QUIT_BTN_Y1), (QUIT_BTN_X2, QUIT_BTN_Y2), (255, 255, 255), 1)
    cv2.putText(img, "QUIT", (QUIT_BTN_X1 + 22, QUIT_BTN_Y1 + 24), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

# -----------------------------------------------------------------
# 4. MAIN GAME LOOP
# -----------------------------------------------------------------
while True:
    if quit_clicked:
        break

    success, cam_img = cap.read()
    if not success:
        break

    cam_img = cv2.flip(cam_img, 1)
    hands, cam_img = detector.findHands(cam_img, flipType=False)
    game_img = np.zeros((GAME_H, GAME_W, 3), dtype=np.uint8)

    # Render static orange brick ground & background
    env.draw_background(game_img, current_speed)
    env.draw_camera_overlay(cam_img, JUMP_THRESHOLD, CROUCH_THRESHOLD, CAM_W)

    hand_detected = False
    if hands:
        hand = hands[0]
        hand_detected = True
        tip = hand["lmList"][8][:2]

        cv2.circle(cam_img, (tip[0], tip[1]), 10, (0, 255, 255), cv2.FILLED)

        # GESTURE CONTROLS & JUMP AUDIO
        if tip[1] < JUMP_THRESHOLD:
            if not dino.is_jumping and not show_tutorial and not game_over:
                dino.jump()
                jump_sound.play()
        elif tip[1] > CROUCH_THRESHOLD:
            dino.crouch(True)
        else:
            dino.crouch(False)

        if not show_tutorial and not game_over:
            speed_ratio = max(0.5, tip[0] / CAM_W)
            current_speed = base_speed * (1 + speed_ratio)

    if not hand_detected:
        dino.crouch(False)

    # -------------------------------------------------------------
    # TUTORIAL / START SCREEN
    # -------------------------------------------------------------
    if show_tutorial:
        cv2.putText(game_img, "DARK RED DINO RUNNER", (GAME_W // 2 - 250, 90), 
                    cv2.FONT_HERSHEY_SIMPLEX, 1.2, (220, 220, 220), 3)
        
        cv2.rectangle(game_img, (150, 130), (850, 330), (40, 35, 45), cv2.FILLED)
        cv2.putText(game_img, "ONE HAND CONTROLS:", (180, 170), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (50, 150, 255), 2)
        cv2.putText(game_img, "- Raise Finger UP (Green Line)    --> JUMP", (180, 215), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (220, 220, 220), 2)
        cv2.putText(game_img, "- Lower Finger DOWN (Red Line)    --> CROUCH", (180, 255), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (220, 220, 220), 2)
        cv2.putText(game_img, "- Move Finger LEFT/RIGHT           --> SPEED CONTROL", (180, 295), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (220, 220, 220), 2)

        dino.draw(game_img, 0)
        c_preview = Cactus(450, GROUND_Y, 35, 60)
        c_preview.draw(game_img)
        b_preview = Bird(700, 340)
        b_preview.draw(game_img, 0)

        # HIGH-CONTRAST TOP OVERLAY INSTRUCTIONS
        if hand_detected:
            if tutorial_start_time is None:
                tutorial_start_time = time.time()
            elapsed = time.time() - tutorial_start_time
            remaining = max(0, int(REQUIRED_HOLD_TIME - elapsed + 0.9))
            
            msg = f"Hand detected! Starting in {remaining}s..."
            cv2.putText(game_img, msg, (GAME_W // 2 - 212, 42), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.9, (10, 10, 10), 4)
            cv2.putText(game_img, msg, (GAME_W // 2 - 210, 40), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 120), 2)

            if elapsed >= REQUIRED_HOLD_TIME:
                show_tutorial = False
                reset_game()
                pygame.mixer.music.play(-1)
        else:
            tutorial_start_time = None
            msg = "SHOW YOUR HAND TO THE CAMERA (OR PRESS SPACE)"
            cv2.putText(game_img, msg, (GAME_W // 2 - 312, 42), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.85, (10, 10, 10), 4)
            cv2.putText(game_img, msg, (GAME_W // 2 - 310, 40), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.85, (0, 235, 255), 2)

    # -------------------------------------------------------------
    # ACTIVE GAMEPLAY LOOP
    # -------------------------------------------------------------
    elif not game_over:
        anim_counter += 1
        anim_frame = (anim_counter // 4) % 2

        dino.update()

        if time.time() - last_spawn_time > max(0.8, 2.2 - (current_speed / 25.0)):
            spawn_obstacle()
            last_spawn_time = time.time()

        dx, dy, dw, dh = dino.get_hitbox()

        # BIRD APPROACH AUDIO CUE
        has_bird = any(isinstance(obs, Bird) for obs in obstacles)
        if has_bird:
            if bird_channel is None or not bird_channel.get_busy():
                bird_channel = bird_sound.play()

        for obs in obstacles[:]:
            obs.update(current_speed)

            # COLLISION DETECTION & HIT AUDIO
            if (dx < obs.x + obs.w and dx + dw > obs.x and
                dy < obs.y + obs.h and dy + dh > obs.y):
                game_over = True
                pygame.mixer.music.stop()
                hit_sound.play()

            if obs.x < -obs.w:
                obstacles.remove(obs)
                score += 10

        dino.draw(game_img, anim_frame)
        for obs in obstacles:
            if obs.type == 'cactus':
                obs.draw(game_img)
            else:
                obs.draw(game_img, anim_frame)

        env.draw_hud(game_img, score, current_speed)

    # -------------------------------------------------------------
    # GAME OVER DISPLAY
    # -------------------------------------------------------------
    if game_over:
        env.draw_game_over(game_img, score)

    # Render Quit UI elements
    draw_quit_button(game_img)

    # -------------------------------------------------------------
    # PIP OVERLAY: CAMERA AT BOTTOM RIGHT
    # -------------------------------------------------------------
    pip_w, pip_h = 240, 180
    cam_resized = cv2.resize(cam_img, (pip_w, pip_h))
    
    x_offset = GAME_W - pip_w - 20
    y_offset = GAME_H - pip_h - 20
    
    # White border frame around PiP feed
    cv2.rectangle(game_img, (x_offset - 2, y_offset - 2), 
                  (x_offset + pip_w + 2, y_offset + pip_h + 2), (255, 255, 255), 2)
    
    # Embed resized camera feed directly onto game image
    game_img[y_offset:y_offset + pip_h, x_offset:x_offset + pip_w] = cam_resized

    # Render single full-screen window
    cv2.imshow("Dino Gesture Game", game_img)

    # -------------------------------------------------------------
    # KEYBOARD CONTROLS & SHORTCUTS
    # -------------------------------------------------------------
    key = cv2.waitKey(1) & 0xFF
    if key == ord('r') or key == ord('R'):
        reset_game()
        pygame.mixer.music.play(-1)
    elif key == ord('h') or key == ord('H'):
        show_tutorial = True
        pygame.mixer.music.stop()
    elif key == ord(' ') or key == ord('\r'):
        if show_tutorial:
            show_tutorial = False
            reset_game()
            pygame.mixer.music.play(-1)
    elif key == ord('q') or key == ord('Q') or key == 27:  # 27 = ESC key
        break

# Cleanup
cap.release()
cv2.destroyAllWindows()
pygame.mixer.quit()