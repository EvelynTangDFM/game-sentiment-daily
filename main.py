#!/usr/bin/env python3
from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

import yaml

from src.reporter import run


def load_config(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def main():
    parser = argparse.ArgumentParser(description="游戏舆情日报生成器")
    parser.add_argument(
        "--date",
        default=date.today().isoformat(),
        help="报告日期，格式 YYYY-MM-DD（默认今天）",
    )
    parser.add_argument(
        "--config",
        default="config.yaml",
        help="配置文件路径（默认 config.yaml）",
    )
    args = parser.parse_args()

    config = load_config(args.config)

    # 将数据路径转为相对于配置文件所在目录的绝对路径
    config_dir = Path(args.config).resolve().parent
    for key in ("posts_path", "tags_path", "hotlist_path"):
        p = Path(config["data"][key])
        if not p.is_absolute():
            config["data"][key] = str(config_dir / p)

    output_dir = Path(config["output"]["dir"])
    if not output_dir.is_absolute():
        config["output"]["dir"] = str(config_dir / output_dir)

    report_path = run(args.date, config)
    print(f"[DONE] 报告已输出至: {report_path}")


if __name__ == "__main__":
    main()
