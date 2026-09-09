import cv2
import numpy as np

class Bird:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.w = 45
        self.h = 35
        self.type = 'bird'

    def update(self, speed):
        self.x -= int(speed)

    def draw(self, img, anim_frame):
        color = (200, 200, 200)
        eye_red = (0, 0, 255)

        # Body & Head
        cv2.rectangle(img, (self.x + 10, self.y + 12), (self.x + 35, self.y + 24), color, cv2.FILLED)
        cv2.fillPoly(img, [np.array([[self.x + 35, self.y + 12], [self.x + 45, self.y + 18], [self.x + 35, self.y + 24]])], color)
        # Tail
        cv2.fillPoly(img, [np.array([[self.x + 10, self.y + 14], [self.x, self.y + 10], [self.x + 10, self.y + 20]])], color)
        # Eye
        cv2.circle(img, (self.x + 38, self.y + 16), 2, eye_red, cv2.FILLED)

        # Flapping Wings Animation
        if anim_frame % 2 == 0:
            cv2.fillPoly(img, [np.array([[self.x + 18, self.y + 12], [self.x + 28, self.y - 5], [self.x + 30, self.y + 12]])], color)
        else:
            cv2.fillPoly(img, [np.array([[self.x + 18, self.y + 24], [self.x + 28, self.y + 35], [self.x + 30, self.y + 24]])], color)