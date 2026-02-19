# game-sentiment-daily

游戏舆情日报生成器：**Python 预处理（时间消歧 + 聚合）+ LLM 撰写（Qwen）**，自动从打标后的玩家评论数据生成结构化 Markdown 日报。附带 Web 管理界面，支持数据上传、热词表维护和 System Prompt 在线编辑。

## 架构

```
posts.csv + tags.csv + hotlist.json
        │
        ▼
   loader.py          读取 CSV / JSON，按 post_id 合并
        │
        ▼
  disambiguator.py    时间窗 + 关键词 → 实体消歧
        │
        ▼
   aggregator.py      L1 → 实体 → L2/L3 三层聚合
        │
        ▼
    prompt.py          拼装 System Prompt + 聚合 JSON
        │
        ▼
   llm_client.py       调用 Qwen API（OpenAI 兼容接口）
        │
        ▼
   Markdown 日报
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置 API Key

编辑 `config.yaml`：

```yaml
llm:
  api_key: "sk-你的通义千问密钥"
```

或通过环境变量：

```bash
export DASHSCOPE_API_KEY="sk-你的密钥"
```

### 3. 运行

**命令行模式**（直接生成报告）：

```bash
python main.py --date 2024-05-20
```

**Web 模式**（带管理界面）：

```bash
python app.py
# 浏览器打开 http://127.0.0.1:5000
```

## 输入数据格式

### posts.csv

| 字段 | 说明 |
|------|------|
| post_id | 帖子唯一 ID |
| content | 帖子正文 |
| publish_time | 发布日期（YYYY-MM-DD） |

### tags.csv

| 字段 | 说明 |
|------|------|
| post_id | 帖子唯一 ID |
| L1_category | 一级分类（角色、活动玩法、系统…） |
| L2_category | 二级分类（角色美术、角色强度…） |
| L3_category | 三级分类（角色外观、角色数值…） |
| sentiment | 情感极性（正面、负面、中性） |

### hotlist.json

```json
[
  {
    "entity_name": "杯中逸事",
    "type": "活动玩法",
    "keywords": ["新活动", "调酒", "杯中"],
    "start_time": "2024-03-27",
    "end_time": "2024-04-15"
  }
]
```

关键词可包含通用词（如"新活动"），通过 `start_time` / `end_time` 时间窗进行消歧，避免不同时期的同名词混淆。

## Web 界面功能

| 区块 | 功能 |
|------|------|
| 数据上传 | 上传 posts.csv 和 tags.csv |
| 热词表维护 | 增删改实体、关键词、时间窗，保存后即时生效 |
| SP 编辑 | 在线修改 System Prompt，保存后生成报告使用新版本 |
| 生成报告 | 选择日期，一键生成，页面内预览并可下载 Markdown |

## 项目结构

```
├── app.py                 # Flask Web 应用
├── main.py                # CLI 入口
├── config.yaml            # 全局配置
├── requirements.txt       # Python 依赖
├── data/
│   ├── posts.csv          # 帖子数据
│   ├── tags.csv           # 打标结果
│   └── hotlist.json       # 实体热词表
├── output/                # 生成的日报和中间 JSON
├── src/
│   ├── loader.py          # 数据加载
│   ├── disambiguator.py   # 时间消歧
│   ├── aggregator.py      # 数据聚合
│   ├── prompt.py          # Prompt 模板
│   ├── llm_client.py      # LLM 调用
│   └── reporter.py        # 主流程编排
├── templates/
│   └── index.html         # Web 前端页面
└── static/
    └── style.css          # 样式
```

## 配置说明

`config.yaml` 中可调整：

- `llm.model`：模型名称，默认 `qwen-plus`
- `llm.temperature`：生成温度，建议 0.3（偏严谨）
- `filter.min_entity_count`：实体最少帖子数，低于此数的实体不纳入报告
- `filter.max_quotes_per_detail`：每个 L2/L3 维度最多引用的玩家原话数量
