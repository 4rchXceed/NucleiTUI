import json
import threading
import pexpect


class NucleiRunner:
    nuclei_path = "nuclei"

    def on_data_callback_def(self, data: dict) -> None:
        print("[NUCLEI OUTPUT]:", data)

    def __init__(self):
        self.on_data_callback = self.on_data_callback_def
        self.current_target = ""
        self.current_outfile = ""
        self.running = False
        self.last_data = {}

    def _run(self, cmd: list[str]) -> str | None:
        self.running = True
        result = pexpect.spawn(" ".join(cmd), encoding="utf-8", timeout=None)
        print(f"[DEBUG]: Subprocess started with PID: {result.pid}")
        output_lines = []
        is_stopped = False
        while not is_stopped:
            line = result.readline()
            if not line:
                is_stopped = True
            else:
                print(line)
                output_lines.append(line)
                try:
                    json_line = json.loads(line)
                    print(json_line)
                    try:
                        self.last_data = json_line
                        self.on_data_callback(json_line)
                    except Exception as e:
                        print(f"[ERROR]: Exception in on_data_callback: {e}")
                except json.JSONDecodeError:
                    pass  # Not a JSON line, ignore
        self.running = False

    def _run_nuclei(
        self,
        target: str,
        template_name: str | None = None,
        severity: str | None = None,
        tags: str | None = None,
        rate_limit: int | None = None,
        output_file: str | None = None,
    ) -> str | None:
        cmd = [self.nuclei_path, "-u", target]

        if template_name:
            cmd.extend(["-t", template_name])
        if severity:
            cmd.extend(["-severity", severity])
        if tags:
            cmd.extend(["-tags", tags])
        if rate_limit:
            cmd.extend(["-rl", str(rate_limit)])
        if output_file:
            cmd.extend(["-o", output_file])

        cmd.extend(["-sj", "-si", "1"])  # Structured JSON output, 1 second interval

        print(f"[DEBUG]: Executing command: {' '.join(cmd)}")

        return threading.Thread(target=self._run, args=(cmd,), daemon=True).start()

    def simple_run(
        self,
        targets: list[str],
        output_file: str | None = None,
        templates: list[str] | None = None,
        severity: str | None = None,
        tags: str | None = None,
        rate_limit: int | None = None,
    ) -> None:
        print(
            "[DEBUG]: Running command with: Targets:", targets, "Templates:", templates
        )
        for target in targets:
            for template in templates or [None]:
                self.current_target = target
                self.current_outfile = output_file or ""
                self._run_nuclei(
                    target, template, severity, tags, rate_limit, output_file
                )  # Decided to run sequentially for simplicity


if __name__ == "__main__":
    runner = NucleiRunner()
    runner.simple_run(
        targets=["http://127.0.0.1:8080"],
        templates=["http/cves/2025"],
        output_file="nuclei_output.txt",
    )
    while True:
        pass  # Keep the main thread alive to allow background threads to run
