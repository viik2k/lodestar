def main() -> None:
    """`gaia-dark`: the terminal UI (src/gaia_dark/tui.py), from the optional `tui` extra."""
    try:
        from gaia_dark.tui import run
    except ModuleNotFoundError as e:
        if e.name not in ("textual", "textual_plotext", "rich"):
            raise
        raise SystemExit(f"{e.name} is not installed: run `uv run --extra tui gaia-dark`") from None
    run()
