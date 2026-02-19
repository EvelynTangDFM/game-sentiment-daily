from __future__ import annotations

import json
from pathlib import Path

from .loader import load_posts, load_tags, load_hotlist, merge_posts_tags
from .disambiguator import resolve_all
from .aggregator import aggregate
from .prompt import build_messages
from .llm_client import build_client, generate_report


def run(
    report_date: str,
    config: dict,
    custom_prompt_path: str | Path | None = None,
) -> str:
    """完整管线：加载 -> 合并 -> 消歧 -> 聚合 -> 调 LLM -> 保存。"""

    data_cfg = config["data"]
    filter_cfg = config.get("filter", {})

    posts = load_posts(data_cfg["posts_path"])
    tags = load_tags(data_cfg["tags_path"])
    hotlist = load_hotlist(data_cfg["hotlist_path"])

    records = merge_posts_tags(posts, tags)
    records = resolve_all(records, hotlist)

    agg_data = aggregate(
        records,
        report_date,
        min_entity_count=filter_cfg.get("min_entity_count", 10),
        max_quotes=filter_cfg.get("max_quotes_per_detail", 3),
    )

    # 可选：保存聚合中间结果供调试
    output_dir = Path(config["output"]["dir"])
    output_dir.mkdir(parents=True, exist_ok=True)
    agg_path = output_dir / f"{report_date}_aggregated.json"
    with open(agg_path, "w", encoding="utf-8") as f:
        json.dump(agg_data, f, ensure_ascii=False, indent=2)
    print(f"[INFO] 聚合数据已保存: {agg_path}")

    system_prompt = None
    if custom_prompt_path and Path(custom_prompt_path).exists():
        system_prompt = Path(custom_prompt_path).read_text(encoding="utf-8")

    client = build_client(config)
    messages = build_messages(agg_data, system_prompt=system_prompt)
    report_md = generate_report(client, messages, config)

    report_path = output_dir / f"{report_date}_日报.md"
    report_path.write_text(report_md, encoding="utf-8")
    print(f"[INFO] 日报已生成: {report_path}")

    return str(report_path)
