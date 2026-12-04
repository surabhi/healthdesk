from healthdesk.run import build_command


def test_command_has_no_tools_and_isolated_settings():
    cmd = build_command("What is PCOS?")
    assert cmd[:2] == ["claude", "-p"]
    assert cmd[cmd.index("--tools") + 1] == ""
    assert cmd[cmd.index("--setting-sources") + 1] == "project"
    assert "--strict-mcp-config" in cmd and "--mcp-config" not in cmd
    assert cmd[cmd.index("--model") + 1] == "sonnet"
    assert "--json-schema" in cmd and "--max-budget-usd" in cmd
