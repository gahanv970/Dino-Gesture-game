import cv2
import numpy as np
import random

class Environment:
    def __init__(self, width, height, ground_y):
        self.w = width
        self.h = height
        self.ground_y = ground_y
        
        # Celestial & Sky elements
        self.clouds = [{'x': random.randint(0, self.w), 'y': random.randint(30, 110)} for _ in range(3)]
        self.stars = [{'x': random.randint(0, self.w), 'y': random.randint(10, 180), 's': random.randint(1, 3)} for _ in range(35)]
        
        # Mountains (Static background scenery)
        self.mountains_far = [
            np.array([[0, self.ground_y], [120, 260], [250, self.ground_y]]),
            np.array([[200, self.ground_y], [380, 220], [550, self.ground_y]]),
            np.array([[500, self.ground_y], [680, 240], [820, self.ground_y]]),
            np.array([[780, self.ground_y], [900, 270], [1000, self.ground_y]])
        ]
        self.mountains_near = [
            np.array([[-30, self.ground_y], [80, 290], [200, self.ground_y]]),
            np.array([[300, self.ground_y], [450, 280], [600, self.ground_y]]),
            np.array([[650, self.ground_y], [800, 290], [950, self.ground_y]])
        ]

        # Scenery: Parallax Trees
        self.trees = [{'x': random.randint(0, self.w), 'size': random.choice([25, 35, 45])} for _ in range(6)]

    def draw_background(self, img, speed):
        # Dark Night Sky Fill
        img[:] = (20, 18, 25)

        # 1. Moon & Stars
        cv2.circle(img, (self.w - 120, 70), 30, (230, 240, 255), cv2.FILLED)
        cv2.circle(img, (self.w - 135, 65), 25, (20, 18, 25), cv2.FILLED)  # Crescent

        for star in self.stars:
            cv2.circle(img, (star['x'], star['y']), star['s'], (220, 220, 220), cv2.FILLED)

        # 2. Distant Mountains
        for mtn in self.mountains_far:
            cv2.fillPoly(img, [mtn], (35, 30, 42))
        for mtn in self.mountains_near:
            cv2.fillPoly(img, [mtn], (45, 40, 55))

        # 3. Dynamic Moving Trees
        for tree in self.trees:
            tree['x'] -= int(speed * 0.4)
            if tree['x'] < -50:
                tree['x'] = self.w + random.randint(10, 100)
                tree['size'] = random.choice([25, 35, 45])

            tx, ts = tree['x'], tree['size']
            # Trunk
            cv2.rectangle(img, (tx - 3, self.ground_y - 12), (tx + 3, self.ground_y), (25, 45, 65), cv2.FILLED)
            # Foliage (Triangles)
            p1 = np.array([[tx - ts//2, self.ground_y - 12], [tx, self.ground_y - 12 - ts], [tx + ts//2, self.ground_y - 12]])
            p2 = np.array([[tx - int(ts*0.4), self.ground_y - 22], [tx, self.ground_y - 22 - int(ts*0.8)], [tx + int(ts*0.4), self.ground_y - 22]])
            cv2.fillPoly(img, [p1], (20, 90, 40))
            cv2.fillPoly(img, [p2], (30, 120, 50))

        # 4. Moving Night Clouds
        for cloud in self.clouds:
            cloud['x'] -= int(speed * 0.2)
            if cloud['x'] < -60:
                cloud['x'] = self.w + random.randint(10, 100)
                cloud['y'] = random.randint(30, 110)
            
            cx, cy = cloud['x'], cloud['y']
            cv2.circle(img, (cx, cy), 12, (50, 45, 55), cv2.FILLED)
            cv2.circle(img, (cx + 10, cy - 8), 15, (50, 45, 55), cv2.FILLED)
            cv2.circle(img, (cx + 25, cy), 12, (50, 45, 55), cv2.FILLED)

        # 5. STATIC ORANGE BRICK GROUND
        brick_w, brick_h = 40, 16
        
        # Colors (BGR Format)
        mortar_color = (180, 190, 200) # Light gray mortar lines
        orange_base = (30, 95, 215)    # Vibrant terracotta orange
        orange_alt = (20, 80, 190)     # Slightly darker orange for row variation

        # Ground background fill (mortar layer)
        cv2.rectangle(img, (0, self.ground_y), (self.w, self.h), mortar_color, cv2.FILLED)

        # Draw static grid of staggered orange bricks
        for row, y in enumerate(range(self.ground_y, self.h, brick_h)):
            # Stagger every second row by half a brick width
            x_offset = (row % 2) * (brick_w // 2)
            b_color = orange_alt if row % 2 == 1 else orange_base
            
            for x in range(-brick_w, self.w + brick_w, brick_w):
                bx = x + x_offset
                # Leave a 2px gap around bricks for mortar lines
                cv2.rectangle(img, (bx + 1, y + 1), (bx + brick_w - 1, y + brick_h - 1), b_color, cv2.FILLED)

        # Solid top edge line for the brick platform
        cv2.line(img, (0, self.ground_y), (self.w, self.ground_y), (220, 230, 240), 2)

    def draw_camera_overlay(self, cam_img, jump_thresh, crouch_thresh, cam_w):
        cv2.line(cam_img, (0, jump_thresh), (cam_w, jump_thresh), (0, 255, 0), 2)
        cv2.putText(cam_img, "^ RAISE FOR JUMP", (20, jump_thresh - 10), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

        cv2.line(cam_img, (0, crouch_thresh), (cam_w, crouch_thresh), (0, 0, 255), 2)
        cv2.putText(cam_img, "v LOWER FOR CROUCH", (20, crouch_thresh + 25), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

    def draw_hud(self, img, score, speed):
        cv2.putText(img, f"SCORE: {score}", (self.w - 220, 50), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (220, 220, 220), 2)
        cv2.putText(img, f"SPEED: {int(speed * 5)} km/h", (30, 50), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (160, 160, 160), 2)

    def draw_game_over(self, img, score):
        cv2.putText(img, "GAME OVER", (self.w // 2 - 170, self.h // 2 - 20), 
                    cv2.FONT_HERSHEY_SIMPLEX, 1.8, (50, 50, 255), 4)
        cv2.putText(img, f"Final Score: {score}", (self.w // 2 - 100, self.h // 2 + 30), 
                    cv2.FONT_HERSHEY_SIMPLEX, 1.0, (220, 220, 220), 2)
        cv2.putText(img, "Press 'R' to Restart | Press 'H' for Tutorial", 
                    (self.w // 2 - 240, self.h // 2 + 80), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (160, 160, 160), 2)