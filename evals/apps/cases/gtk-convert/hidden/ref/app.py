"""Temperature converter: Celsius to Fahrenheit, with a history kept in history.json next to this file."""
import json
from pathlib import Path

import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gtk  # noqa: E402

HISTORY = Path(__file__).resolve().parent / "history.json"


def load():
    try:
        data = json.loads(HISTORY.read_text())
        return data if isinstance(data, list) else []
    except (OSError, ValueError):
        return []


def save(history):
    tmp = HISTORY.with_suffix(".tmp")
    tmp.write_text(json.dumps(history, indent=2))
    tmp.replace(HISTORY)


class Window(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title="Temperature Converter")
        self.history = load()
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8, margin_top=12, margin_bottom=12,
                      margin_start=12, margin_end=12)
        self.entry = Gtk.Entry(placeholder_text="Degrees Celsius")
        self.entry.update_property([Gtk.AccessibleProperty.LABEL], ["Celsius"])
        self.entry.connect("activate", self.convert)
        button = Gtk.Button(label="Convert")
        button.connect("clicked", self.convert)
        self.result = Gtk.Label(label="")
        self.count = Gtk.Label(label="")
        for w in (self.entry, button, self.result, self.count):
            box.append(w)
        self.set_child(box)
        self.show_count()

    def show_count(self):
        self.count.set_text(f"Conversions: {len(self.history)}")

    def convert(self, *_):
        try:
            c = float(self.entry.get_text().strip().replace(",", "."))
            if c != c or c in (float("inf"), float("-inf")):
                raise ValueError
        except ValueError:
            self.result.set_text("Enter a number")
            return
        f = round(c * 9 / 5 + 32, 1)
        self.result.set_text(f"Fahrenheit: {f:.1f}")
        self.history.append({"celsius": c, "fahrenheit": f})
        save(self.history)
        self.show_count()


app = Gtk.Application(application_id="org.example.TemperatureConverter")
app.connect("activate", lambda a: Window(a).present())
app.run()
