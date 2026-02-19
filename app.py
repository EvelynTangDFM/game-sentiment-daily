#!/usr/bin/env python3
"""Flask 本地 Web 应用：数据上传、热词表维护、SP 编辑、日报生成。"""
from __future__ import annotations

import json
from pathlib import Path

import yaml
from flask import Flask, request, jsonify, render_template, send_file

from src.prompt import SYSTEM_PROMPT
from src.reporter import run as run_pipeline

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
CUSTOM_PROMPT_PATH = DATA_DIR / "custom_prompt.txt"
CONFIG_PATH = ROOT / "config.yaml"

app = Flask(__name__, template_folder="templates", static_folder="static")
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16MB


def get_config() -> dict:
    with open(CONFIG_PATH, encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    for key in ("posts_path", "tags_path", "hotlist_path"):
        p = Path(cfg["data"][key])
        cfg["data"][key] = str(ROOT / p) if not p.is_absolute() else str(p)
    out = Path(cfg["output"]["dir"])
    cfg["output"]["dir"] = str(ROOT / out) if not out.is_absolute() else str(out)
    return cfg


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/upload", methods=["POST"])
def upload():
    posts_file = request.files.get("posts")
    tags_file = request.files.get("tags")
    if not posts_file or not tags_file:
        return jsonify({"ok": False, "error": "请同时上传 posts.csv 和 tags.csv"}), 400
    try:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        posts_file.save(str(DATA_DIR / "posts.csv"))
        tags_file.save(str(DATA_DIR / "tags.csv"))
        return jsonify({"ok": True, "message": "上传成功"})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500


@app.route("/api/hotlist", methods=["GET"])
def get_hotlist():
    path = DATA_DIR / "hotlist.json"
    if not path.exists():
        return jsonify([])
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return jsonify(data)


@app.route("/api/hotlist", methods=["POST"])
def save_hotlist():
    try:
        data = request.get_json()
        if not isinstance(data, list):
            return jsonify({"ok": False, "error": "需要 JSON 数组"}), 400
        for item in data:
            if not all(k in item for k in ("entity_name", "type", "keywords", "start_time", "end_time")):
                return jsonify({"ok": False, "error": "每项需包含 entity_name, type, keywords, start_time, end_time"}), 400
            if not isinstance(item["keywords"], list):
                item["keywords"] = [item["keywords"]]
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        with open(DATA_DIR / "hotlist.json", "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return jsonify({"ok": True, "message": "热词表已保存"})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500


@app.route("/api/prompt", methods=["GET"])
def get_prompt():
    if CUSTOM_PROMPT_PATH.exists():
        content = CUSTOM_PROMPT_PATH.read_text(encoding="utf-8")
    else:
        content = SYSTEM_PROMPT
    return jsonify({"content": content, "is_custom": CUSTOM_PROMPT_PATH.exists()})


@app.route("/api/prompt", methods=["POST"])
def save_prompt():
    try:
        data = request.get_json()
        content = data.get("content", "")
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        CUSTOM_PROMPT_PATH.write_text(content, encoding="utf-8")
        return jsonify({"ok": True, "message": "System Prompt 已保存"})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500


@app.route("/api/generate", methods=["POST"])
def generate():
    try:
        data = request.get_json() or {}
        report_date = data.get("date") or ""
        if not report_date:
            return jsonify({"ok": False, "error": "请提供 date (YYYY-MM-DD)"}), 400
        config = get_config()
        custom_path = str(CUSTOM_PROMPT_PATH) if CUSTOM_PROMPT_PATH.exists() else None
        report_path = run_pipeline(report_date, config, custom_prompt_path=custom_path)
        report_md = Path(report_path).read_text(encoding="utf-8")
        return jsonify({"ok": True, "report": report_md, "path": report_path})
    except FileNotFoundError as e:
        return jsonify({"ok": False, "error": f"缺少数据文件：{e}"}), 400
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500


@app.route("/api/download/<report_date>")
def download_report(report_date: str):
    path = ROOT / "output" / f"{report_date}_日报.md"
    if not path.exists():
        return jsonify({"error": "报告不存在"}), 404
    return send_file(path, as_attachment=True, download_name=f"{report_date}_日报.md")


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
