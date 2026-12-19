#!/usr/bin/env python3
"""罗切侠 chatbot：罗切斯特有烦恼的朋友都可以找他聊天。

用法:
    python3 chat.py

聊天中输入 /reset 清空对话，/quit 退出。
"""

import sys
from pathlib import Path

import anthropic

MODEL = "claude-opus-5-5"
PERSONA = (Path(__file__).parent / "persona.md").read_text(encoding="utf-8")


def reply(client: anthropic.Anthropic, messages: list) -> str | None:
    response = client.beta.messages.create(
        model=MODEL,
        max_tokens=16000,
        system=PERSONA,
        messages=messages,
        cache_control={"type": "ephemeral"},
        output_config={"effort": "low"},
        # 模型因安全策略拒答时，由服务端自动换模型重试
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
    )
    if response.stop_reason == "refusal":
        return None
    # 把完整 content 放回历史（包含 thinking 块），下一轮原样带上
    messages.append({"role": "assistant", "content": response.content})
    return "".join(b.text for b in response.content if b.type == "text").strip()


def main() -> None:
    client = anthropic.Anthropic()
    messages: list = []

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
            messages.clear()
            print("（已清空）\n")
            continue

        messages.append({"role": "user", "content": text})
        try:
            answer = reply(client, messages)
        except anthropic.AuthenticationError:
            sys.exit("没有可用的 API 凭证：先运行 `ant auth login`，或设置 ANTHROPIC_API_KEY。")
        except anthropic.RateLimitError:
            messages.pop()
            print("（被限流了，等一会儿再发）\n")
            continue
        except anthropic.APIStatusError as e:
            messages.pop()
            print(f"（API 错误 {e.status_code}: {e.message}）\n")
            continue
        except anthropic.APIConnectionError:
            messages.pop()
            print("（网络连不上，稍后再试）\n")
            continue

        if answer is None:
            messages.pop()
            print("（这条模型不接，换个说法）\n")
            continue
        for line in answer.splitlines():
            if line.strip():
                print(f"罗切侠: {line.strip()}")
        print()


if __name__ == "__main__":
    main()
