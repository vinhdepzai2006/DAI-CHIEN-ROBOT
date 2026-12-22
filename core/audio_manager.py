"""Âm thanh. Nếu thiếu file hoặc không có loa thì tự bỏ qua, game vẫn chạy.
Đặt nhạc vào assets/audio/music/<tên>.ogg hoặc .mp3, hiệu ứng vào assets/audio/sfx/<tên>.wav"""
import pygame

import config


class AudioManager:
    def __init__(self):
        self.enabled = True
        try:
            pygame.mixer.init()
        except pygame.error:
            self.enabled = False
        self.music_volume = 0.7
        self.sfx_volume = 0.8
        self._cache = {}
        self._music_name = None

    def set_volumes(self, music, sfx):
        self.music_volume, self.sfx_volume = music, sfx
        if self.enabled:
            pygame.mixer.music.set_volume(music)

    def play_sfx(self, name, loops=0):
        if not self.enabled:
            return None
        sfx_dir = config.ASSETS_DIR / "audio" / "sfx"
        path = next(
            (sfx_dir / f"{name}{extension}" for extension in (".mp3", ".wav")
             if (sfx_dir / f"{name}{extension}").exists()),
            None,
        )
        if path is None:
            return None
        stat = path.stat()
        file_version = (str(path), stat.st_mtime_ns, stat.st_size)
        cached = self._cache.get(name)
        if cached is None or cached[0] != file_version:
            self._cache[name] = (file_version, pygame.mixer.Sound(str(path)))
        sound = self._cache[name][1]
        sound.set_volume(self.sfx_volume)
        return sound.play(loops=loops)

    def stop_sfx(self, name):
        if self.enabled and name in self._cache:
            self._cache[name][1].stop()

    def play_music(self, name):
        if not self.enabled:
            return
        if self._music_name == name and pygame.mixer.music.get_busy():
            return
        music_dir = config.ASSETS_DIR / "audio" / "music"
        path = None
        for extension in (".ogg", ".mp3"):
            candidate = music_dir / f"{name}{extension}"
            if candidate.exists():
                path = candidate
                break
        if path is None:
            return
        pygame.mixer.music.load(str(path))
        pygame.mixer.music.set_volume(self.music_volume)
        pygame.mixer.music.play(-1)
        self._music_name = name
