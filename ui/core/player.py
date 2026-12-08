import locale
from mpv import MPV


class Player:
    def __init__(self) -> None:
        locale.setlocale(locale.LC_NUMERIC, "C")
        self.mpv = MPV(ytdl=True, video=False, ytdl_format="bestaudio/best")
        self.mpv.volume = 50

    def play_song(self, video_id: str) -> None:
        url = f"https://youtu.be/{video_id}"
        self.mpv.pause = False
        self.mpv.play(url)

    def toggle_player(self) -> bool:
        self.mpv.pause = not self.mpv.pause
        return bool(self.mpv.pause)

    def seek(self, seconds: float) -> None:
        if self.mpv.time_pos is not None:
            self.mpv.seek(seconds)

    def volume(self, amount:int) -> None:
        if amount > 0 and self.mpv.volume < 100: self.mpv.volume += amount
        if amount < 0 and self.mpv.volume > 0: self.mpv.volume += amount

    def get_volume(self) -> int:
        return self.mpv.volume

    def start_from_beginning(self) -> None:
        self.mpv.time_pos = 0;

    @property
    def time_pos(self) -> float:
        return float(self.mpv.time_pos or 0.0)

    @property
    def song_end(self) -> bool:
        return self.mpv.eof_reached
