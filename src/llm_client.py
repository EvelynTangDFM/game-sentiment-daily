from __future__ import annotations

import os

from openai import OpenAI


def build_client(config: dict) -> OpenAI:
    llm_cfg = config["llm"]
    api_key = llm_cfg.get("api_key") or os.environ.get("DASHSCOPE_API_KEY", "")
    return OpenAI(base_url=llm_cfg["base_url"], api_key=api_key)


def generate_report(client: OpenAI, messages: list[dict], config: dict) -> str:
    llm_cfg = config["llm"]
    resp = client.chat.completions.create(
        model=llm_cfg["model"],
        messages=messages,
        temperature=llm_cfg.get("temperature", 0.3),
        max_tokens=llm_cfg.get("max_tokens", 4096),
    )
    return resp.choices[0].message.content
