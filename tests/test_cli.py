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
