from __future__ import annotations


def resolve_entity(content: str, publish_time: str, hotlist: list[dict]) -> tuple[str, str]:
    """根据发布时间 + 关键词匹配，将一条帖子归属到具体实体。

    Returns:
        (entity_name, entity_type)  匹配失败时返回 ("未识别", "未识别")
    """
    best_name = "未识别"
    best_type = "未识别"
    best_hits = 0

    for item in hotlist:
        if not (item["start_time"] <= publish_time <= item["end_time"]):
            continue
        hits = sum(1 for kw in item["keywords"] if kw in content)
        if hits > best_hits:
            best_hits = hits
            best_name = item["entity_name"]
            best_type = item["type"]

    return best_name, best_type


def resolve_all(records: list[dict], hotlist: list[dict]) -> list[dict]:
    """批量为每条记录添加 entity_name 和 entity_type 字段。"""
    for rec in records:
        name, etype = resolve_entity(rec["content"], rec["publish_time"], hotlist)
        rec["entity_name"] = name
        rec["entity_type"] = etype
    return records
