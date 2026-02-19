from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


def load_posts(path: str | Path) -> list[dict]:
    df = pd.read_csv(path, dtype={"post_id": str})
    df["publish_time"] = pd.to_datetime(df["publish_time"]).dt.strftime("%Y-%m-%d")
    return df.to_dict(orient="records")


def load_tags(path: str | Path) -> list[dict]:
    df = pd.read_csv(path, dtype={"post_id": str})
    return df.to_dict(orient="records")


def load_hotlist(path: str | Path) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def merge_posts_tags(posts: list[dict], tags: list[dict]) -> list[dict]:
    """按 post_id 将 posts 和 tags 合并为一条完整记录。"""
    tag_map: dict[str, dict] = {}
    for t in tags:
        tag_map.setdefault(t["post_id"], []).append(t)

    merged: list[dict] = []
    for post in posts:
        pid = post["post_id"]
        tag_entries = tag_map.get(pid, [])
        if not tag_entries:
            continue
        for tag in tag_entries:
            record = {**post, **{k: v for k, v in tag.items() if k != "post_id"}}
            merged.append(record)
    return merged
