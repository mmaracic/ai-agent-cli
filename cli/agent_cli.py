from collections.abc import Callable
from enum import Enum
from pathlib import Path

from openhands.sdk.conversation.base import BaseConversation
from openhands.sdk.conversation.exceptions import ConversationRunError
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from agent.open_hands_agent import OpenHandsAgent


class Command(Enum):
    EXIT = "exit"
    HELP = "help"
    NEW = "new"
    WORKSPACE = "workspace"


def parse_command(message: str) -> Command | None:
    stripped = message.strip().lower()
    if stripped in {"/exit", "/quit", "/q"}:
        return Command.EXIT
    if stripped in {"/help", "/?"}:
        return Command.HELP
    if stripped in {"/clear", "/new"}:
        return Command.NEW

    command_parts = stripped.split(maxsplit=1)
    command = command_parts[0] if command_parts else ""
    if command in {"/workspace", "/cd"}:
        return Command.WORKSPACE
    return None


class ConversationCli:
    def __init__(
        self,
        agent: OpenHandsAgent,
        workspace: Path,
        console: Console | None = None,
        input_reader: Callable[[], str] | None = None,
    ) -> None:
        self.agent = agent
        self.workspace = workspace
        self.console = console or Console()
        self.input_reader = input_reader or self._read_input

    def run(self) -> int:
        self._show_welcome()
        conversation = self._new_conversation()

        try:
            while True:
                try:
                    message = self.input_reader().strip()
                except (EOFError, KeyboardInterrupt):
                    self.console.print()
                    break

                if not message:
                    continue

                command = parse_command(message)
                if command is Command.EXIT:
                    break
                if command is Command.HELP:
                    self._show_help()
                    continue
                if command is Command.NEW:
                    conversation.close()
                    self.console.clear()
                    self._show_welcome()
                    conversation = self._new_conversation()
                    continue
                if command is Command.WORKSPACE:
                    path = message.strip().split(maxsplit=1)
                    if len(path) < 2 or not path[1].strip():
                        self.console.print(
                            "[yellow]Usage:[/] /workspace <existing-folder>"
                        )
                        continue

                    value = path[1].strip()
                    if (
                        len(value) >= 2
                        and value[0] == value[-1]
                        and value[0] in {"'", '"'}
                    ):
                        value = value[1:-1]
                    if not value:
                        self.console.print(
                            "[yellow]Usage:[/] /workspace <existing-folder>"
                        )
                        continue

                    workspace = self._resolve_workspace(value)
                    if workspace is None:
                        continue

                    next_conversation = self.agent.build_conversation(workspace)
                    conversation.close()
                    self.workspace = workspace
                    conversation = next_conversation
                    self.console.clear()
                    self._show_welcome()
                    continue
                if message.startswith("/"):
                    self.console.print(
                        f"[yellow]Unknown command:[/] {message.split()[0]}. "
                        "Use /help to list commands."
                    )
                    continue

                try:
                    with self.console.status(
                        "[bold cyan]Agent is working...[/bold cyan]",
                        spinner="dots",
                    ):
                        conversation.send_message(message)
                        conversation.run()
                except KeyboardInterrupt:
                    conversation.interrupt()
                    self.console.print("[yellow]Agent interrupted.[/yellow]")
                except ConversationRunError as exc:
                    self.console.print(f"[bold red]Agent error:[/] {exc}")
        finally:
            conversation.close()

        self.console.print("[dim]Goodbye.[/dim]")
        return 0

    def _new_conversation(self) -> BaseConversation:
        return self.agent.build_conversation(self.workspace)

    def _resolve_workspace(self, value: str) -> Path | None:
        workspace = Path(value).expanduser()
        if not workspace.is_absolute():
            workspace = self.workspace / workspace

        try:
            workspace = workspace.resolve(strict=True)
        except (OSError, RuntimeError):
            self.console.print(
                f"[bold red]Invalid workspace:[/] {value} does not exist."
            )
            return None

        if not workspace.is_dir():
            self.console.print(
                f"[bold red]Invalid workspace:[/] {workspace} is not a directory."
            )
            return None

        return workspace

    def _read_input(self) -> str:
        return self.console.input("[bold cyan]>[/bold cyan] ", markup=True)

    def _show_welcome(self) -> None:
        self.console.print(
            Panel.fit(
                "[bold cyan]OpenHands Agent[/bold cyan]\n"
                f"[dim]Workspace: {self.workspace}[/dim]\n"
                "[dim]Type /help for commands. Ctrl+C interrupts or exits.[/dim]",
                border_style="cyan",
            )
        )

    def _show_help(self) -> None:
        table = Table(title="Commands", show_header=False, box=None)
        table.add_column(style="bold cyan")
        table.add_column()
        table.add_row("/help, /?", "Show available commands")
        table.add_row("/new, /clear", "Start a fresh conversation")
        table.add_row(
            "/workspace, /cd <folder>",
            "Change workspace to an existing folder",
        )
        table.add_row("/exit, /quit, /q", "Exit the agent")
        self.console.print(table)
