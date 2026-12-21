import io
from pathlib import Path
from unittest.mock import Mock

import pytest
from rich.console import Console

from cli.agent_cli import Command, ConversationCli, parse_command


@pytest.fixture
def console() -> Console:
    return Console(file=io.StringIO(), force_terminal=False)


def test_parse_command_aliases() -> None:
    assert parse_command("/exit") is Command.EXIT
    assert parse_command(" /QUIT ") is Command.EXIT
    assert parse_command("/?") is Command.HELP
    assert parse_command("/new") is Command.NEW
    assert parse_command("/workspace /tmp") is Command.WORKSPACE
    assert parse_command("/cd relative/path") is Command.WORKSPACE
    assert parse_command("Implement a feature") is None


def test_reuses_conversation_for_multiple_turns(console: Console) -> None:
    conversation = Mock()
    agent = Mock()
    agent.build_conversation.return_value = conversation
    messages = iter(["First task", "Follow-up task", "/exit"])

    app = ConversationCli(
        agent,
        Path("/workspace"),
        console=console,
        input_reader=lambda: next(messages),
    )

    assert app.run() == 0
    assert agent.build_conversation.call_count == 1
    assert [
        call.args[0] for call in conversation.send_message.call_args_list
    ] == ["First task", "Follow-up task"]
    assert conversation.run.call_count == 2
    conversation.close.assert_called_once_with()


def test_new_command_replaces_conversation(console: Console) -> None:
    first = Mock()
    second = Mock()
    agent = Mock()
    agent.build_conversation.side_effect = [first, second]
    messages = iter(["First task", "/clear", "New task", "/exit"])

    app = ConversationCli(
        agent,
        Path("/workspace"),
        console=console,
        input_reader=lambda: next(messages),
    )

    app.run()

    assert agent.build_conversation.call_count == 2
    first.close.assert_called_once_with()
    second.close.assert_called_once_with()
    first.send_message.assert_called_once_with("First task")
    second.send_message.assert_called_once_with("New task")


def test_workspace_command_replaces_conversation(
    console: Console, tmp_path: Path
) -> None:
    current_workspace = tmp_path / "current"
    new_workspace = tmp_path / "new workspace"
    current_workspace.mkdir()
    new_workspace.mkdir()
    first = Mock()
    second = Mock()
    agent = Mock()
    agent.build_conversation.side_effect = [first, second]
    messages = iter(
        [' /WORKSPACE "../new workspace" ', "Task in new workspace", "/exit"]
    )

    app = ConversationCli(
        agent,
        current_workspace,
        console=console,
        input_reader=lambda: next(messages),
    )

    app.run()

    assert agent.build_conversation.call_args_list == [
        ((current_workspace,),),
        ((new_workspace.resolve(),),),
    ]
    first.close.assert_called_once_with()
    second.send_message.assert_called_once_with("Task in new workspace")
    second.close.assert_called_once_with()


@pytest.mark.parametrize("invalid_path", ["missing", "file.txt"])
def test_workspace_command_rejects_invalid_path(
    console: Console, tmp_path: Path, invalid_path: str
) -> None:
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    (tmp_path / "file.txt").write_text("not a folder")
    conversation = Mock()
    agent = Mock()
    agent.build_conversation.return_value = conversation
    messages = iter([f"/workspace ../{invalid_path}", "Still here", "/exit"])

    app = ConversationCli(
        agent,
        workspace,
        console=console,
        input_reader=lambda: next(messages),
    )

    app.run()

    agent.build_conversation.assert_called_once_with(workspace)
    conversation.send_message.assert_called_once_with("Still here")
    conversation.close.assert_called_once_with()
    output = console.file.getvalue()
    assert "Invalid workspace" in output


def test_workspace_command_requires_path(console: Console, tmp_path: Path) -> None:
    conversation = Mock()
    agent = Mock()
    agent.build_conversation.return_value = conversation
    messages = iter(["/workspace", "/exit"])

    app = ConversationCli(
        agent,
        tmp_path,
        console=console,
        input_reader=lambda: next(messages),
    )

    app.run()

    agent.build_conversation.assert_called_once_with(tmp_path)
    output = console.file.getvalue()
    assert "Usage:" in output
    conversation.close.assert_called_once_with()
