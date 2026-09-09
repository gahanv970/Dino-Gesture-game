import os
import pygame

class SoundManager:
    def __init__(self):
        # Initialize pygame mixer for audio playback
        pygame.mixer.init()
        
        # Paths based on project structure
        sound_dir = os.path.join(os.path.dirname(__file__), "sounds")
        
        self.jump_sound = pygame.mixer.Sound(os.path.join(sound_dir, "jump.mp3"))
        self.bird_sound = pygame.mixer.Sound(os.path.join(sound_dir, "bird.mp3"))
        self.hit_sound = pygame.mixer.Sound(os.path.join(sound_dir, "hit.mp3"))
        
        # Load background music
        self.backtune_path = os.path.join(sound_dir, "backtune.mp3")
        pygame.mixer.music.load(self.backtune_path)
        
        # Set background music volume to 40% (0.4)
        pygame.mixer.music.set_volume(0.4)
        
        self.bird_channel = None

    def start_background_music(self):
        # -1 plays the background music on a continuous loop
        pygame.mixer.music.play(-1)

    def stop_background_music(self):
        pygame.mixer.music.stop()

    def play_jump(self):
        self.jump_sound.play()

    def play_bird_cue(self):
        # Avoid overlapping bird sounds by using a dedicated channel check
        if self.bird_channel is None or not self.bird_channel.get_busy():
            self.bird_channel = self.bird_sound.play()

    def play_hit(self):
        self.stop_background_music()
        self.hit_sound.play()