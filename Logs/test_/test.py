"""
TUI (Text User Interface) application for running different types of API/Endpoint tests.

Uses Python's curses library to provide a menu-driven interface.

Features:
- Welcome screen
- Main menu with options: Manual Testing, CRUD Testing, DRF-Swagger Testing, Exit
- Submenu for Manual Testing (All + individual JSON files)
- Result display and graceful exit
- Clean separation of concerns (menus, actions, display logic)
"""

import curses
from dataclasses import dataclass
from typing import List, Optional, Callable

import glob

from configs import crud_test_configs, drf_test_configs
from utils.crud_endpoint_unittest import EndpointCRUDUnitTesting
from utils.drf_api_unittesting import DRFAPIUnitTesting
from utils.manual_unittesting import ManualEndpointUnitTesting


def get_manual_test_json_paths() -> List[str]:
    """
    Return list of all JSON test files in the manual_test_json directory.

    Returns:
        List[str]: Paths to JSON files (e.g. 'manual_test_json/example.json')
    """
    return glob.glob("manual_test_json/*.json")


@dataclass(frozen=True)
class MenuOption:
    """Immutable representation of a single menu item."""
    title: str
    key: str                      # unique identifier (e.g. 'manual', 'crud', filename)
    action: Optional[Callable[[str], None]] = None
    next_menu_index: Optional[int] = None


@dataclass
class Menu:
    """A single menu screen with title and list of selectable options."""
    title: str
    options: List[MenuOption]


class EndpointTester:
    """Main controller for the curses-based endpoint testing TUI."""

    def __init__(self, stdscr: curses.window):
        self.stdscr = stdscr
        self._setup_curses()

        self.running = True
        self.current_menu_idx = 0
        self.selected_idx = 0

        self.menus: List[Menu] = self._build_menus()
        self._results: List[str] = []           # accumulated messages

    def _setup_curses(self) -> None:
        """Configure curses environment (colors, cursor, timeout, etc.)."""
        curses.curs_set(0)              # Hide cursor
        self.stdscr.timeout(100)        # Non-blocking getch with timeout
        curses.start_color()
        curses.init_pair(1, curses.COLOR_BLACK, curses.COLOR_WHITE)   # selected / highlight
        curses.init_pair(2, curses.COLOR_CYAN, curses.COLOR_BLACK)     # titles & headers
        curses.init_pair(3, curses.COLOR_GREEN, curses.COLOR_BLACK)    # success / welcome

    def _build_menus(self) -> List[Menu]:
        """Construct the menu hierarchy."""
        manual_options = [
            MenuOption("All Manual Tests", "all", action=self._run_all_manual_tests),
        ]

        for path in get_manual_test_json_paths():
            filename = path.split("\\")[-1] if "\\" in path else path.split("/")[-1]
            manual_options.append(
                MenuOption(filename, path, action=self._run_single_manual_test)
            )

        manual_options.append(
            MenuOption("Back", "back", next_menu_index=0)
        )

        return [
            # Menu 0: Main
            Menu(
                title="Endpoint Tester - Main Menu",
                options=[
                    MenuOption("Manual Testing", "manual", next_menu_index=1),
                    MenuOption("CRUD Testing", "crud", action=self._run_crud_tests),
                    MenuOption("DRF-Swagger Testing", "drf-swagger", action=self._run_drf_swagger_tests),
                    MenuOption("Exit", "exit", action=self._exit_program),
                ]
            ),
            # Menu 1: Manual Testing submenu
            Menu(title="Manual Testing", options=manual_options),
        ]

    # ─────────────────────────────────────────────────────────────
    #               Display Methods
    # ─────────────────────────────────────────────────────────────

    def _show_welcome(self) -> None:
        """Display splash/welcome screen."""
        self.stdscr.clear()
        lines = [
            "═══════════════════════════════════════════════",
            "       Welcome to Endpoint Tester TUI          ",
            "  Test your APIs quickly and stylishly!        ",
            "═══════════════════════════════════════════════",
        ]
        for i, line in enumerate(lines):
            self.stdscr.addstr(i + 2, 4, line, curses.color_pair(3) | curses.A_BOLD)

        self.stdscr.addstr(len(lines) + 4, 4, "Press any key to continue...", curses.A_DIM)
        self.stdscr.refresh()
        self.stdscr.getch()

    def _render_current_menu(self) -> None:
        """Draw the active menu with highlighted selection."""
        self.stdscr.clear()
        menu = self.menus[self.current_menu_idx]

        # Header
        header = f" {menu.title} "
        width = len(header) + 4
        self.stdscr.addstr(0, 0, "═" * width, curses.color_pair(2))
        self.stdscr.addstr(1, 2, header, curses.color_pair(2) | curses.A_BOLD)
        self.stdscr.addstr(2, 0, "═" * width, curses.color_pair(2))

        # Options
        for i, opt in enumerate(menu.options):
            y = i + 4
            prefix = "→ " if i == self.selected_idx else "  "
            text = f"{prefix}{opt.title}"
            if i == self.selected_idx:
                self.stdscr.attron(curses.color_pair(1))
                self.stdscr.addstr(y, 2, text)
                self.stdscr.attroff(curses.color_pair(1))
            else:
                self.stdscr.addstr(y, 2, text)

        # Footer help
        help_y = len(menu.options) + 6
        self.stdscr.addstr(help_y, 2, "↑ ↓ : Navigate    ENTER : Select", curses.A_DIM)

        self.stdscr.refresh()

    def _show_temporary_message(self, message: str, pause: bool = True) -> None:
        """Display a message (e.g. "Test started...") and wait for key if requested."""
        self.stdscr.clear()
        self.stdscr.addstr(3, 4, message, curses.color_pair(3) | curses.A_BOLD)
        if pause:
            self.stdscr.addstr(5, 4, "Press any key to continue...", curses.A_DIM)
            self.stdscr.refresh()
            self.stdscr.getch()
        else:
            self.stdscr.refresh()
            curses.napms(1200)  # brief flash

    def _show_final_results(self) -> None:
        """Display accumulated results before exit."""
        self.stdscr.clear()
        self.stdscr.addstr(1, 2, "Test Session Summary:", curses.color_pair(2) | curses.A_BOLD)

        for i, msg in enumerate(self._results):
            self.stdscr.addstr(i + 3, 4, f"• {msg}")

        self.stdscr.addstr(len(self._results) + 5, 4,
                           "Thank you for using Endpoint Tester!",
                           curses.color_pair(3))
        self.stdscr.addstr(len(self._results) + 7, 4, "Press any key to exit...", curses.A_DIM)
        self.stdscr.refresh()
        self.stdscr.getch()

    # ─────────────────────────────────────────────────────────────
    #               Action Handlers
    # ─────────────────────────────────────────────────────────────

    def _run_single_manual_test(self, json_path: str) -> None:
        """Run one manual test from the selected JSON file."""
        self._results.append(f"Manual test started: {json_path}")
        self._show_temporary_message(f"Running manual test: {json_path.split('/')[-1]}")
        # Actual test execution happens after curses wrapper
        # We just record choice here

    def _run_all_manual_tests(self, _: str) -> None:
        """Mark that all manual tests should be executed."""
        self._results.append("All manual tests requested")
        self._show_temporary_message("All manual tests will be executed")

    def _run_crud_tests(self, _: str) -> None:
        self._results.append("CRUD tests requested")
        self._show_temporary_message("CRUD tests will be executed")

    def _run_drf_swagger_tests(self, _: str) -> None:
        self._results.append("DRF-Swagger tests requested")
        self._show_temporary_message("DRF-Swagger tests will be executed")

    def _exit_program(self, _: str) -> None:
        """Signal to stop the main loop."""
        self.running = False

    # ─────────────────────────────────────────────────────────────
    #               Main Loop
    # ─────────────────────────────────────────────────────────────

    def run(self) -> dict:
        """
        Execute the TUI event loop.

        Returns:
            dict: Selection info so caller can run actual tests after curses cleanup
                  Example: {'type': 'manual', 'target': 'all'} or {'type': 'crud'}
        """
        self._show_welcome()

        while self.running:
            self._render_current_menu()

            try:
                key = self.stdscr.getch()
            except KeyboardInterrupt:
                self.running = False
                continue

            menu = self.menus[self.current_menu_idx]

            if key == curses.KEY_UP and self.selected_idx > 0:
                self.selected_idx -= 1
            elif key == curses.KEY_DOWN and self.selected_idx < len(menu.options) - 1:
                self.selected_idx += 1
            elif key in (curses.KEY_ENTER, 10, 13):
                option = menu.options[self.selected_idx]

                if option.action:
                    option.action(option.key)

                if option.next_menu_index is not None:
                    self.current_menu_idx = option.next_menu_index
                    self.selected_idx = 0

                # After action, check if we should exit
                if not self.running:
                    break

        self._show_final_results()

        # Return decision to caller (outside curses context)
        selected_option = self.menus[self.current_menu_idx].options[self.selected_idx]

        if selected_option.key == "exit":
            return {"type": "exit"}

        if selected_option.key == "crud":
            return {"type": "crud"}

        if selected_option.key == "drf-swagger":
            return {"type": "drf-swagger"}

        # Manual testing branch
        if selected_option.key == "all":
            return {"type": "manual", "target": "all"}

        if selected_option.key.endswith(".json") or "\\" in selected_option.key:
            return {"type": "manual", "target": selected_option.key}

        # fallback
        return {"type": "unknown"}


def main(stdscr: curses.window) -> dict:
    """Entry point for curses.wrapper."""
    tester = EndpointTester(stdscr)
    return tester.run()


if __name__ == "__main__":
    selection = curses.wrapper(main)

    # ── Execute actual tests outside curses ────────────────────────────────

    match selection.get("type"):
        case "crud":
            tester = EndpointCRUDUnitTesting(**crud_test_configs)
            tester.run_test()

        case "drf-swagger":
            tester = DRFAPIUnitTesting(**drf_test_configs)
            tester.run_test()

        case "manual":
            target = selection.get("target")
            if target == "all":
                for path in get_manual_test_json_paths():
                    print(f"\nRunning manual test: {path}")
                    ManualEndpointUnitTesting(endpoint_json_path=path).run_test()
            elif target:
                print(f"\nRunning manual test: {target}")
                ManualEndpointUnitTesting(endpoint_json_path=target).run_test()

        case "exit" | "unknown" | None:
            print("No test selected or exit requested.")