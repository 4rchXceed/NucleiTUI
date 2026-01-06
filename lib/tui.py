from textual.app import App
from textual.widgets import (
    Header,
    Button,
    Input,
    TextArea,
    Static,
    ListView,
    Label,
    ListItem,
    Digits,
)
from textual.containers import HorizontalGroup, VerticalGroup, Horizontal
from lib.nuclei import NucleiRunner
from textual_fspicker import FileOpen
from textual import work, on, events
import os


class NucleiTUIButtonsView(HorizontalGroup):
    def compose(self):
        yield Button("Run Nuclei", id="run_nuclei")
        yield Button("Exit", id="exit_button")
        yield Button("View running status", id="view_running_status")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        button_id = event.button.id
        if button_id == "run_nuclei":
            self.remove()
            self.parent.mount(self.create_run_nuclei_view())
        elif event.button.id == "exit_button":
            self.remove()
            self.app.exit()
        elif button_id == "view_running_status":
            self.remove()
            self.parent.mount(StatsView())

    def create_run_nuclei_view(self):
        return RunNucleiOptionsView(self)


class RunNucleiOptionsView(VerticalGroup):
    def __init__(
        self, *children, name=None, id=None, classes=None, disabled=False, markup=True
    ):
        super().__init__(
            *children,
            name=name,
            id=id,
            classes=classes,
            disabled=disabled,
            markup=markup,
        )

        self.options = {
            "templates": [],
            "output_file": None,
            "target_url": None,
        }
        self.hidden = True

    def on_mount(self):
        self.app.title = "Nuclei TUI - Configure Scan Options"
        self.hidden = False

    def compose(self):
        yield Input(
            placeholder="Enter Templates (separated by , )",
            id="templates_input",
        )
        yield Button("Set Output file", id="set_output_file")
        yield Input(
            placeholder="Here will be displayed the output file path",
            disabled=True,
            id="output_file_display",
        )
        yield Input(
            placeholder="Enter Targets URL (separated by , )",
            id="target_url_input",
            value="http://example.com",
        )
        yield Button("Start Scan", disabled=True, id="start_scan_button")
        yield Button("Back", id="back_button")  # TODO

    def run(self):
        nuclei_runner: NucleiRunner = NucleiTUIApp.nuclei_runner
        nuclei_runner.simple_run(
            templates=self.options["templates"],
            output_file=self.options["output_file"],
            targets=self.options["target_url"],
        )

    @on(Input.Changed)
    def on_input_chganged(self, _: Input.Changed) -> None:
        try:
            if self.hidden:
                return
            template_input = self.query_one("#templates_input", Input)
            target_url_input = self.query_one("#target_url_input", Input)
            start_scan_button = self.query_one("#start_scan_button", Button)
            self.options["templates"] = [
                t.strip() for t in template_input.value.split(",")
            ]
            self.options["target_url"] = [
                t.strip() for t in target_url_input.value.split(",")
            ]
            if (
                self.options["templates"]
                and len(self.options["templates"]) > 0
                and self.options["output_file"]
                and os.path.exists(self.options["output_file"])
                and self.options["target_url"]
                and len(self.options["target_url"]) > 0
            ):
                start_scan_button.disabled = False
            else:
                start_scan_button.disabled = True
        except:  # Else it... just crashes with "NoMatches: No nodes match '#templates_input' on RunNucleiOptionsView()" (the second time I click the button)
            pass

    def on_button_pressed(self, event: Button.Pressed) -> None:
        button_id = event.button.id
        if button_id == "set_output_file":
            self.file_chooser()
        elif button_id == "start_scan_button":
            self.run()
            self.parent.parent.mount(NucleiTUIButtonsView())
            self.hidden = True
            self.remove()
        elif button_id == "back_button":
            existing_views = self.app.query("NucleiTUIButtonsView")
            for view in existing_views:
                view.remove()
            self.remove()
            self.parent.parent.mount(NucleiTUIButtonsView())

    @work
    async def file_chooser(self):
        if save_to := await self.parent.parent.push_screen_wait(
            FileOpen(title="Select Output file", must_exist=False)
        ):
            if not os.path.exists(save_to):
                open(save_to, "w").close()
            self.options["output_file"] = str(save_to)
            output_display = self.query_one("#output_file_display", Input)
            output_display.value = str(save_to)


class LogTextArea(TextArea):
    def append_text(self, text: str) -> None:
        with open("nuclei_tui.log", "a") as log_file:
            log_file.write(text)
        self.text += text
        self.scroll_end(animate=False)

    @on(events.Print)
    def on_print(self, event: events.Print) -> None:
        self.append_text(event.text + "\n")


class StatsView(VerticalGroup):
    def __init__(
        self, *children, name=None, id=None, classes=None, disabled=False, markup=True
    ):
        super().__init__(
            *children,
            name=name,
            id=id,
            classes=classes,
            disabled=disabled,
            markup=markup,
        )
        self.list_items = []

    def on_mount(self):
        NucleiTUIApp.nuclei_runner.on_data_callback = self.update_stats
        try:
            self.update_stats({})
        except:
            pass

    def compose(self):
        with Horizontal():
            yield Label(
                "Duration:",
            )
            yield Digits("0", id="duration")
            yield Label(
                "Requests Sent:",
            )
            yield Digits("0", id="requests_sent")
            yield Label(
                "Vulnerabilities Found:",
            )
            yield Digits("0", id="vulnerabilities_found")
            yield Label(
                "Percent Complete:",
            )
            yield Digits("0%", id="percent_complete")
        yield Label("Vulnerabilities:", id="vulnerabilities_label")
        yield ListView(
            *self.list_items,
            id="vulnerabilities_list",
        )
        yield Input(
            id="vulnerabilities_input",
            value="No running scans.",
        )
        yield Button("Back", id="back_button")

    @on(Button.Pressed)
    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "back_button":
            self.remove()
            self.parent.parent.mount(NucleiTUIButtonsView())

    def update_stats(self, _: dict):
        self.app.call_from_thread(self._update_stats_ui)

    def _update_stats_ui(self):
        data = NucleiTUIApp.nuclei_runner.last_data
        if not NucleiTUIApp.nuclei_runner.running:
            self.query_one("#vulnerabilities_input", Input).value = "No running scans."
            return

        self.query_one("#duration", Digits).update(str(data.get("duration", "0")))
        self.query_one("#requests_sent", Digits).update(str(data.get("requests", "0")))
        self.query_one("#vulnerabilities_found", Digits).update(
            str(data.get("matched", "0"))
        )
        self.query_one("#percent_complete", Digits).update(
            str(data.get("percent", "0%"))
        )

        list_view = self.query_one("#vulnerabilities_list", ListView)

        if os.path.isfile(NucleiTUIApp.nuclei_runner.current_outfile):
            with open(
                NucleiTUIApp.nuclei_runner.current_outfile, "r", encoding="utf-8"
            ) as f:
                vulnerabilities = f.readlines()
            list_view.clear()
            for vuln in vulnerabilities:
                print(vuln)
                list_view.append(ListItem(Label(vuln, markup=False)))


class NucleiTUIApp(App[None]):
    nuclei_runner: NucleiRunner = None  # Arg, duck I'm going to do this.

    def __init__(
        self, driver_class=None, css_path=None, watch_css=False, ansi_color=False
    ):
        super().__init__(driver_class, css_path, watch_css, ansi_color)
        self.datas = {}
        self.is_on_stats_view = False
        self.stats_view = None

    def handle_nuclei_output(self, data: str):
        self.post_message(events.Print(self, data))
        self.datas = data

    def on_mount(self):
        NucleiTUIApp.nuclei_runner = NucleiRunner()
        NucleiTUIApp.nuclei_runner.on_data_callback = self.handle_nuclei_output
        self.title = "Nuclei TUI"
        self.begin_capture_print(self.query_one("#output_area"))
        print("---- LOGS ----")

    def compose(self):
        yield Header(
            "NucleiTUI",
        )
        yield LogTextArea(id="output_area", read_only=True)
        yield NucleiTUIButtonsView()
