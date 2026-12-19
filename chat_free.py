#!/usr/bin/env python3
"""罗切侠 chatbot（不需要 API key 的版本）。

通过本机已登录的 Claude Code 命令行生成回复，用的是你 Claude 账号的额度。
前提：已安装 Claude Code 并登录（终端里能运行 `claude`）。

用法:
    python3 chat_free.py

聊天中输入 /reset 清空对话，/quit 退出。
"""

import shutil
import subprocess
import sys
from pathlib import Path

PERSONA = (Path(__file__).parent / "persona.md").read_text(encoding="utf-8")


def build_prompt(history: list[tuple[str, str]]) -> str:
    if len(history) == 1:
        return history[0][1]
    lines = ["下面是到目前为止的聊天记录，请接着以罗切侠的身份回复对方最新的一条。\n"]
    for who, text in history:
        lines.append(f"{'对方' if who == 'user' else '罗切侠'}：{text}")
    return "\n".join(lines)


def reply(claude: str, history: list[tuple[str, str]]) -> str:
    result = subprocess.run(
        [
            claude, "-p",
            "--system-prompt", PERSONA,
            "--tools", "",                 # 纯聊天，不给任何工具
            "--no-session-persistence",    # 不把聊天存进 Claude Code 的会话记录
        ],
        input=build_prompt(history),
        capture_output=True,
        text=True,
        timeout=180,
    )
    if result.returncode != 0:
        raise RuntimeError((result.stderr or result.stdout).strip() or "claude 命令失败")
    return result.stdout.strip()


def main() -> None:
    claude = shutil.which("claude")
    if not claude:
        sys.exit("找不到 claude 命令：请先安装并登录 Claude Code（https://claude.com/claude-code）。")

    history: list[tuple[str, str]] = []
    print("罗切侠已上线（AI 聊天机器人，虚构角色）。/reset 清空，/quit 退出。\n")
    while True:
        try:
            text = input("你: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if not text:
            continue
        if text == "/quit":
            return
        if text == "/reset":
            history.clear()
            print("（已清空）\n")
            continue

        history.append(("user", text))
        try:
            answer = reply(claude, history)
        except subprocess.TimeoutExpired:
            history.pop()
            print("（等太久没回，再发一次试试）\n")
            continue
        except RuntimeError as e:
            history.pop()
            print(f"（出错了：{e}）\n")
            continue

        history.append(("assistant", answer))
        for line in answer.splitlines():
            if line.strip():
                print(f"罗切侠: {line.strip()}")
        print()


if __name__ == "__main__":
    main()
