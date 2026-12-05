from mpv import MPV


class Player:
    def __init__(self) -> None:
        self.mpv = MPV(ytdl=True, video=False, ytdl_format="bestaudio/best")

    def play_song(self, video_id: str) -> None:
        url = f"https://youtu.be/{video_id}"
        self.mpv.play(url)


if __name__ == "__main__":
    song = input()
    Player.play_song(Player(), video_id=song)
