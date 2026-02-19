from __future__ import annotations

from collections import defaultdict


def aggregate(
    records: list[dict],
    report_date: str,
    min_entity_count: int = 10,
    max_quotes: int = 3,
) -> dict:
    """按 L1 -> entity -> L2/L3 三层聚合，生成供 LLM 消费的结构化 JSON。"""

    # 第一层分桶：L1 -> entity_name -> 记录列表
    buckets: dict[str, dict[str, list[dict]]] = defaultdict(lambda: defaultdict(list))
    for rec in records:
        if rec.get("entity_name") == "未识别":
            continue
        l1 = rec["L1_category"]
        entity = rec["entity_name"]
        buckets[l1][entity].append(rec)

    l1_data: dict = {}

    for l1, entities in buckets.items():
        l1_data[l1] = {}
        for entity, recs in entities.items():
            if len(recs) < min_entity_count:
                continue

            total = len(recs)
            neg_count = sum(1 for r in recs if r.get("sentiment") == "负面")
            neg_rate = f"{round(neg_count / total * 100)}%" if total else "0%"

            # 按 L2+L3 聚合详情
            detail_buckets: dict[tuple[str, str], list[dict]] = defaultdict(list)
            for r in recs:
                key = (r["L2_category"], r["L3_category"])
                detail_buckets[key].append(r)

            details = []
            for (l2, l3), items in detail_buckets.items():
                quotes = [it["content"] for it in items[:max_quotes]]
                summary_parts = quotes[:2]
                details.append(
                    {
                        "L2": l2,
                        "L3": l3,
                        "count": len(items),
                        "summary": "；".join(summary_parts),
                        "quotes": quotes,
                    }
                )

            l1_data[l1][entity] = {
                "count": total,
                "sentiment_neg_rate": neg_rate,
                "details": details,
            }

        # 清理空 L1
        if not l1_data[l1]:
            del l1_data[l1]

    return {"report_date": report_date, "L1_DATA": l1_data}
