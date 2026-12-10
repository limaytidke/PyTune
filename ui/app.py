from typing import override

from textual import work
from textual.app import App
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.widgets import Input, OptionList, Static, ProgressBar, Label, Rule
from textual.widgets.option_list import Option
from textual.binding import Binding

from core.player import Player
from core.resolver import search_the_song,make_playlist

class MusicControls(App):
    BINDINGS = [
        Binding("q", "quit", "Quit"),
        Binding("space", "toggle_player", "Pause", priority=False),
        Binding("p", "toggle_player", "Pause", priority=False),
        Binding("left", "rewind_5_seconds", "Rewind 5s", priority=False),
        Binding("right", "forward_5_seconds", "Forward 5s", priority=False),
        Binding("up", "increase_volume", "Increases Volume by 1", priority=False),
        Binding("down", "decrease_volume", "Decreases Volume by 1", priority=False),
        Binding("0", "start_from_beginning", "Starts the song again", priority=False),
        Binding("n", "play_next_song", "Plays the next Song", priority=False),
        Binding("b", "play_previous_song", "Plays the previous Song", priority=False),
    ]

    def __init__(self,*args,**kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.player = Player()
        self.song_is_paused = False
        self.current_song = None
        self.current_song_duration: float = 0
        self.current_song_progress = 0


    def _is_focused(self) -> bool:
        return False

    def action_toggle_player(self) -> None:
        if self._is_focused():
            return
        self.song_is_paused = self.player.toggle_player()
        self._refresh_transport_label()

    def _sync_progress(self) -> None:
        pass

    def _refresh_transport_label(self) -> None:
        pass
    
    def _song_ended(self) -> bool:
        return int(self.current_song_duration - self.current_song_progress) in [1]
       
    def action_rewind_5_seconds(self) -> None:
        if self._is_focused():
            return
        self.player.seek(-5)
        self._sync_progress()

    def action_forward_5_seconds(self) -> None:
        if self._is_focused():
            return
        self.player.seek(5)
        self._sync_progress()

    def action_increase_volume(self) -> None:
        if self._is_focused():
            return
        self.player.volume(1)
    
    def action_decrease_volume(self) -> None:
        if self._is_focused():
            return
        self.player.volume(-1)

    def action_play_next_song(self) -> None:
        pass

    def action_play_previous_song(self) -> None:
        pass

    def action_start_from_beginning(self) -> None:
        self.player.start_from_beginning()


class PyTune(MusicControls):
    CSS_PATH = "styles.tcss"

    keybinds = f"Tab -> switch focus\nspace -> pause\nleft,right(when progress is focused) -> seek +5,-5\nCtrl + q -> quit"

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.current_results: list[dict] = []
        self.queue = []
        self.current_song_number = 0

    def compose(self):
        with Horizontal(classes="main_box"):
            with Vertical(classes="actions"):
                yield Input(placeholder="Search here", id="search_box")
                with Horizontal(classes="song_details"):
                    with Vertical(classes="current_playlist"):
                        yield Static("Current Playlist: ")
                        yield Rule()
                        yield OptionList("Nothing is playing yet", id="currently_playing")
                    with Vertical():
                        with Vertical(classes="preview_song"):
                            yield Static("Preview Song: ",id="preview_song_heading")
                            yield Rule()
                            yield Static("hello",id="preview_song_metadata")
                        with Vertical(classes="current_song"):
                            yield Static("Current Song: ",id="current_song_heading")
                            yield Rule()
                            yield Static("hello",id="current_song_metadata")
                with Horizontal(classes="functions"):
                    yield ProgressBar(total=self.current_song_duration or None, show_eta=False,id="progress_bar")
                    yield Label(f"Nothing is playing",id="playback_status")

            with Vertical(classes="playlist_keybinds"):
                with VerticalScroll():
                    yield OptionList("None", id="search_results")
                    yield Label(self.keybinds,id="keybinds")

    def on_mount(self) -> None:
        self.set_interval(0.5, self._sync_progress)

    def start_track(self) -> None:
        self.song_is_paused = False
        self.current_song_progress = 0
        bar = self.query_one(ProgressBar)
        bar.update(total=self.current_song_duration or None, progress=0)
        self._update_details_pane("#current_song_metadata",self.current_song)
        self._refresh_transport_label()

    def _update_details_pane(self,pane,song_details) -> None:
        details_to_show = ['title','artists','views','duration','category']
        if song_details:
            metadata_block = self.query_one(pane,Static);
            metadata = ""
            for detail in details_to_show:
                if not isinstance(detail,list):
                    metadata += f"{detail.capitalize()} : {song_details.get(detail) if detail is not None else 'Unknown'}\n"
                else:
                    metadata += f"{detail.capitalize()} : {song_details.get(detail)[0].get('name') if detail is not None else 'Unknown'}\n"
            metadata_block.update(metadata)
    
    @override
    def _is_focused(self) -> bool:
        return isinstance(self.focused,ProgressBar)

    @override
    def _sync_progress(self) -> None:
        if self._song_ended():
            self.control_playing_sequence(song_complete=True);

        if self.current_song_duration > 0 and not self.song_is_paused:
            bar = self.query_one(ProgressBar)
            self.current_song_progress = min(self.player.time_pos, self.current_song_duration)
            bar.update(progress=self.current_song_progress)

    @override
    def _refresh_transport_label(self) -> None:
        icon = "▶︎" if self.song_is_paused else "▐▐"
        self.query_one("#playback_status", Label).update(f"◁ -5  {icon}  +5 ▷")

    @override
    def action_play_next_song(self) -> None:
        self.control_playing_sequence(song_complete=True)

    @override
    def action_play_previous_song(self) -> None:
        if self.current_song_number > 0:
            self.current_song_number -= 1
        self.control_playing_sequence(song_complete=False)

    def on_option_list_option_highlighted(self, event: OptionList.OptionHighlighted) -> None:
        if 0 <= event.option_index < len(self.current_results):
            self._update_details_pane("#preview_song_metadata",self.current_results[event.option_index])


    def on_option_list_option_selected(self, event: OptionList.OptionSelected) -> None:
        if event.option_list.id == "search_results":
            self.update_playlist(event)
        if event.option_list.id == "currently_playing":
            self.current_song_number = event.option_index
            self.control_playing_sequence(song_complete=False)

    def on_input_submitted(self, event: Input.Submitted) -> None:
        song_to_search = event.value.strip()
        if not song_to_search:
            return
        option = self.query_one("#search_results", OptionList)
        option.clear_options()
        option.add_option("Searching...")
        self.set_focus(option)
        self.search_the_song(song_to_search)

    def update_playlist(self, event) -> None:
        if 0 <= event.option_index < len(self.current_results):
            song = self.current_results[event.option_index]
            video_id = song.get("videoId")
            if video_id:
                self.queue = make_playlist(video_id)
                self.show_search_results("#currently_playing", self.queue)
                self.current_song_number = 0
                self.control_playing_sequence(song_complete=False)

    def control_playing_sequence(self,song_complete):
        if len(self.queue) == 0:
            return
        if song_complete and self.current_song_number < len(self.queue) - 1:
            self.current_song_number += 1
            self.current_song_progress = 0
        current_song = self.queue[self.current_song_number]
        self.current_song = current_song
        self.current_song_duration = self.convert_time_to_duration_seconds(current_song.get('length'))
        self.query_one("#currently_playing",OptionList).highlighted = self.current_song_number
        self.play_the_song(current_song.get('videoId'))

    def convert_time_to_duration_seconds(self,time:str) -> int:
        time_length = time.count(':')
        if time_length == 0:
            return int(time_length)
        if time_length == 1:
            m,s = map(int,time.split(':'))
            return 60 * m + s
        h,m,s = map(int,time.split(':'))
        return 3600 * h + 60 * m + s

    @work(thread=True, exclusive=True)
    def play_the_song(self, video_id: str) -> None:
        self.call_from_thread(self._sync_progress)
        self.player.play_song(video_id)
        self.call_from_thread(self.start_track)


    @work(thread=True, exclusive=True)
    def search_the_song(self, song_to_search: str) -> None:
        songs = search_the_song(song_to_search)
        self.call_from_thread(self.show_search_results, "#search_results" ,songs)

    def show_search_results(self, pane, songs: list[dict]) -> None:
        self.current_results = songs
        options = self.query_one(pane, OptionList)
        options.clear_options()
        for index,song in enumerate(songs):
            title = song.get("title") or "Unknown Title"
            artists = song.get("artists") or [{"name": "Unknown"}]
            artist_name = artists[0].get("name") or "Unknown"
            options.add_option(Option(f"{index+1}. {title} [bold]by {artist_name}"))
            options.add_option(None)
        options.highlighted = 0


if __name__ == "__main__":
    app = PyTune()
    app.run()
