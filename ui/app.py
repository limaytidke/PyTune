from textual.app import App
from textual.widgets import Input, Static, Label
from textual.containers import Horizontal,Vertical, VerticalScroll


class PyTune(App):
    CSS_PATH = "styles.tcss"
    def compose(self):
        with Horizontal(id="main_box"):
            with Vertical(id="actions"):
                yield Input(placeholder="Search here",classes="search_box")
                yield Static("middle left",classes="cover_art")
                yield Static("lower left",classes="progress_bar")

            
            with VerticalScroll():
                yield Static("right",classes="playlist")

    def on_input_submitted(self, event: Input.Submitted):
        search: str = event.value.strip()
        if search == "":
            return

if __name__ == "__main__":
    app = PyTune()
    app.run()
