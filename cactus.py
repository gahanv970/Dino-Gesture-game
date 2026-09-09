import cv2

class Cactus:
    def __init__(self, x, ground_y, w, h):
        self.x = x
        self.w = w
        self.h = h
        self.y = ground_y - h
        self.type = 'cactus'

    def update(self, speed):
        self.x -= int(speed)

    def draw(self, img):
        color = (20, 180, 50)
        highlight = (60, 240, 100)

        # Main Stem
        cv2.rectangle(img, (self.x + self.w // 3, self.y), 
                      (self.x + (2 * self.w) // 3, self.y + self.h), color, cv2.FILLED)
        cv2.line(img, (self.x + self.w // 3 + 3, self.y), 
                 (self.x + self.w // 3 + 3, self.y + self.h), highlight, 1)

        # Left Branch
        cv2.rectangle(img, (self.x, self.y + self.h // 3), 
                      (self.x + self.w // 3, self.y + self.h // 3 + 6), color, cv2.FILLED)
        cv2.rectangle(img, (self.x, self.y + self.h // 6), 
                      (self.x + 6, self.y + self.h // 3), color, cv2.FILLED)
        
        # Right Branch
        cv2.rectangle(img, (self.x + (2 * self.w) // 3, self.y + self.h // 2), 
                      (self.x + self.w, self.y + self.h // 2 + 6), color, cv2.FILLED)
        cv2.rectangle(img, (self.x + self.w - 6, self.y + self.h // 4), 
                      (self.x + self.w, self.y + self.h // 2), color, cv2.FILLED)