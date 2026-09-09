import cv2
import numpy as np
import pygame

class Dino:
    def __init__(self, x, ground_y):
        self.x = x
        self.ground_y = ground_y
        
        self.w_normal = 55
        self.h_normal = 60
        self.w_crouch = 70
        self.h_crouch = 35
        
        self.y = ground_y - self.h_normal
        self.is_jumping = False
        self.is_crouching = False
        self.jump_velocity = 0
        self.gravity = 1.6

    def jump(self):
        if not self.is_jumping:
            self.is_jumping = True
            self.jump_velocity = -22
            self.is_crouching = False

    def crouch(self, state):
        if not self.is_jumping:
            self.is_crouching = state

    def update(self):
        if self.is_jumping:
            self.y += self.jump_velocity
            self.jump_velocity += self.gravity
            if self.y >= self.ground_y - self.h_normal:
                self.y = self.ground_y - self.h_normal
                self.is_jumping = False

    def get_hitbox(self):
        curr_w = self.w_crouch if self.is_crouching and not self.is_jumping else self.w_normal
        curr_h = self.h_crouch if self.is_crouching and not self.is_jumping else self.h_normal
        curr_y = self.ground_y - curr_h if not self.is_jumping else self.y
        return self.x, int(curr_y), curr_w, curr_h

    def draw(self, img, anim_frame):
        x, y, curr_w, curr_h = self.get_hitbox()
        
        dark_red = (15, 15, 140)     # Shadow details / stripes (BGR)
        main_red = (30, 40, 220)     # Primary skin color
        belly_orange = (50, 130, 240) # Underbelly texture
        eye_yellow = (0, 255, 255)   # Glowing eye
        pupil_black = (10, 10, 10)
        teeth_white = (230, 230, 230)

        if not (self.is_crouching and not self.is_jumping):
            # --- STANDING / RUNNING RED DINO ---
            cv2.rectangle(img, (x + 10, y + 20), (x + 40, y + 50), main_red, cv2.FILLED)
            cv2.rectangle(img, (x + 20, y + 28), (x + 35, y + 48), belly_orange, cv2.FILLED)
            
            cv2.rectangle(img, (x + 25, y), (x + 55, y + 22), main_red, cv2.FILLED)
            cv2.rectangle(img, (x + 42, y + 16), (x + 52, y + 20), teeth_white, cv2.FILLED)
            
            # Textured Red Scales / Stripes
            cv2.line(img, (x + 12, y + 22), (x + 22, y + 22), dark_red, 2)
            cv2.line(img, (x + 10, y + 30), (x + 20, y + 30), dark_red, 2)
            cv2.line(img, (x + 12, y + 38), (x + 22, y + 38), dark_red, 2)
            cv2.line(img, (x + 28, y + 5), (x + 35, y + 5), dark_red, 2)

            # Glowing Eye
            cv2.rectangle(img, (x + 42, y + 4), (x + 47, y + 9), eye_yellow, cv2.FILLED)
            cv2.circle(img, (x + 45, y + 6), 1, pupil_black, cv2.FILLED)
            
            # Arm
            cv2.rectangle(img, (x + 35, y + 28), (x + 45, y + 33), main_red, cv2.FILLED)
            cv2.line(img, (x + 45, y + 33), (x + 47, y + 36), dark_red, 2)
            
            # Tail
            cv2.fillPoly(img, [np.array([[x + 10, y + 25], [x, y + 30], [x + 10, y + 42]])], main_red)

            # Legs
            if self.is_jumping:
                cv2.rectangle(img, (x + 15, y + 50), (x + 22, y + 60), main_red, cv2.FILLED)
                cv2.rectangle(img, (x + 30, y + 50), (x + 37, y + 60), main_red, cv2.FILLED)
            else:
                if anim_frame % 2 == 0:
                    cv2.rectangle(img, (x + 15, y + 50), (x + 22, y + 60), main_red, cv2.FILLED)
                    cv2.rectangle(img, (x + 28, y + 50), (x + 38, y + 53), main_red, cv2.FILLED)
                else:
                    cv2.rectangle(img, (x + 15, y + 50), (x + 25, y + 53), main_red, cv2.FILLED)
                    cv2.rectangle(img, (x + 30, y + 50), (x + 37, y + 60), main_red, cv2.FILLED)
        else:
            # --- DUCKING RED DINO ---
            cv2.rectangle(img, (x + 15, y + 10), (x + 55, y + 30), main_red, cv2.FILLED)
            cv2.rectangle(img, (x + 25, y + 18), (x + 45, y + 28), belly_orange, cv2.FILLED)

            cv2.line(img, (x + 20, y + 12), (x + 30, y + 12), dark_red, 2)
            cv2.line(img, (x + 35, y + 12), (x + 45, y + 12), dark_red, 2)

            cv2.rectangle(img, (x + 45, y), (x + 70, y + 18), main_red, cv2.FILLED)
            cv2.rectangle(img, (x + 60, y + 12), (x + 68, y + 16), teeth_white, cv2.FILLED)

            cv2.rectangle(img, (x + 60, y + 4), (x + 65, y + 9), eye_yellow, cv2.FILLED)
            cv2.circle(img, (x + 62, y + 6), 1, pupil_black, cv2.FILLED)

            cv2.fillPoly(img, [np.array([[x + 15, y + 12], [x, y + 18], [x + 15, y + 25]])], main_red)

            if anim_frame % 2 == 0:
                cv2.rectangle(img, (x + 20, y + 30), (x + 27, y + 35), main_red, cv2.FILLED)
                cv2.rectangle(img, (x + 40, y + 30), (x + 50, y + 33), main_red, cv2.FILLED)
            else:
                cv2.rectangle(img, (x + 20, y + 30), (x + 30, y + 33), main_red, cv2.FILLED)
                cv2.rectangle(img, (x + 40, y + 30), (x + 47, y + 35), main_red, cv2.FILLED)
                import pygame
pygame.init()
print("Pygame is working perfectly!")
