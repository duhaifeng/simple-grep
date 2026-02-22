# Simple Grep – 词法检索验证项目

验证"基于 grep/词法检索 + 采样"能否比纯 RAG 获得更好的 recall 效果（面向大规模聊天记录的证据召回场景）。

## 项目结构

```
simple-grep/
  server/           Python 后端（核心检索库 + FastAPI + CLI）
  web/              Vue 3 前端（搜索 / 数据管理 / 配置调参 / 评测看板）
  configs/          Stage A 默认配置（YAML）
  data/             本地数据目录（gitignore）
  eval/             评测标注集
  docs/             设计文档
  scripts/          辅助脚本
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
cd web && npm install
```

### 2. 生成样本数据

```bash
python scripts/make_sample.py
```

### 3. CLI 搜索

```bash
python -m server.app.cli search --query "订单号12345" --data data/raw/sample_chat.jsonl
```

### 4. 启动后端 API

```bash
python -m uvicorn server.app.main:app --reload --port 8000
```

API 文档：http://localhost:8000/docs

### 5. 启动前端

```bash
cd web && npm run dev
```

访问：http://localhost:5173

## 功能页面

- **搜索**：输入 query → 展示召回的证据块（高亮命中词）
- **数据管理**：上传/选择 jsonl 文件，预览消息
- **配置调参**：可视化编辑 Stage A 参数（归一化/查询/检索/窗口/去重/预算）
- **评测看板**：运行 Recall@K 评测，对比不同配置效果

## 数据格式

输入 jsonl，每行一条消息：

```json
{"conversation_id":"c1","message_id":1,"ts":"2026-02-20T09:00:00Z","speaker":"user","text":"..."}
```

## 核心流水线（Stage A）

```
Query → 解析(锚点+关键词) → 词法召回(scan/rg) → 窗口扩展 → 打分 → 去重 → 预算控制 → 候选输出
```
