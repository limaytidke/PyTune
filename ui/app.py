from textual import work
from textual.app import App
from textual.widgets import Input, OptionList, Static, Label
from textual.containers import Horizontal, Vertical, VerticalScroll
from core.resolver import search_song
from core.player import Player


class PyTune(App):
    CSS_PATH = "styles.tcss"

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.current_results = []
        self.player = Player()

    def compose(self):
        with Horizontal(id="main_box"):
            with Vertical(id="actions"):
                yield Input(placeholder="Search here", classes="search_box")
                yield Static("middle left", classes="cover_art")
                yield Static("lower left", classes="progress_bar")

            with VerticalScroll():
                yield OptionList("None", classes="playlist", id="song_options")

    def on_input_submitted(self, event: Input.Submitted):
        song_to_search: str = event.value.strip()
        if song_to_search == "":
            return
        option = self.query_one("#song_options", OptionList)
        option.clear_options()
        option.add_option("Searching...")
        self.set_focus(option)
        self.search_the_song(song_to_search)

    def on_option_list_option_selected(self, event: OptionList.OptionSelected) -> None:
        if 0 <= event.option_index < len(self.current_results):
            song = self.current_results[event.option_index]
            video_id = song.get("videoId")
            self.play_the_song(video_id)

    @work(thread=True, exclusive=True)
    def play_the_song(self, video_id: str) -> None:
        self.call_from_thread(self._set_status, "Loading stream...")
        self.player.play_song(video_id)
        self.call_from_thread(self._set_status, "Playing")

    def _set_status(self, text: str) -> None:
        art = self.query_one(".cover_art", Static)
        art.update(text)

    @work(thread=True, exclusive=True)
    def search_the_song(self, song_to_search: str):
        songs = search_song(song_to_search)
        self.call_from_thread(self.show_search_results, songs)

    def show_search_results(self, songs):
        self.current_results = songs
        options = self.query_one("#song_options", OptionList)
        options.clear_options()
        for song in songs:
            options.add_option(
                f"Title: {song.get('title')} |artists: {song.get('artists')[0].get('name')}"
            )


if __name__ == "__main__":
    app = PyTune()
    app.run()
