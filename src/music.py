import itertools

import pygame

from settings import FPS, MUSIC_VOLUME, MUSIC_FADE_SECONDS, MUSIC_MOODS


class Music:
    # Each mood plays on its own channel the whole time. Switching mood just
    # turns one channel's volume down and the other's up, so they crossfade.
    def __init__(self):
        self.enabled = pygame.mixer.get_init() is not None  # no sound device -> stay silent
        if not self.enabled:
            return
        pygame.mixer.set_num_channels(max(8, pygame.mixer.get_num_channels()))
        self.playlists = {}
        self.channels = {}
        self.volumes = {}
        for i, (mood, names) in enumerate(MUSIC_MOODS.items()):
            sounds = [pygame.mixer.Sound(f"public/audio/{name}.ogg") for name in names]
            self.playlists[mood] = itertools.cycle(sounds)
            pygame.mixer.set_reserved(i + 1)  # keep this channel for music only
            self.channels[mood] = pygame.mixer.Channel(i)
            self.volumes[mood] = 0.0
        self.step = 1 / (MUSIC_FADE_SECONDS * FPS)

    def update(self, mood):
        if not self.enabled:
            return
        for name, channel in self.channels.items():
            target = 1.0 if name == mood else 0.0
            vol = self.volumes[name]
            vol = min(target, vol + self.step) if vol < target else max(target, vol - self.step)
            self.volumes[name] = vol
            if not channel.get_busy():
                channel.play(next(self.playlists[name]))  # song ended: next one in the list
            channel.set_volume(vol * MUSIC_VOLUME)
