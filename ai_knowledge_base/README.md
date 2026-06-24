# AI 知识库助手

自动爬取 Hacker News AI 相关文章，基于向量搜索 + DeepSeek 的 RAG 问答系统。

## 功能

- **自动爬取** — 从 Hacker News 抓取 AI 相关热门文章
- **向量分类** — 自动将文章分类（agent / llm / multimodal / reasoning / application）
- **语义搜索** — 基于向量相似度的知识检索
- **AI 问答** — 基于检索到的知识，用 DeepSeek 生成回答
- **Streamlit 界面** — 浏览器操作，三标签页：浏览 / 问答 / 设置

## 快速开始

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 配置 API Key
# 在 .env 文件中写入：
# DEEPSEEK_API_KEY=sk-your-key-here

# 3. 运行
cd ai_knowledge_base
python -c "from database import *; init_db()"   # 初始化数据库
streamlit run app.py                             # 启动网页
```

首次运行需要下载 embedding 模型（约 80MB），国内用户建议设置镜像：

```bash
set HF_ENDPOINT=https://hf-mirror.com
streamlit run app.py
```

## 技术栈

| 组件 | 技术 |
|------|------|
| 爬虫 | HN API + requests |
| 数据库 | SQLite（三表：articles / chunks / categories） |
| 向量模型 | paraphrase-multilingual-MiniLM-L12-v2 |
| LLM | DeepSeek API（兼容 OpenAI SDK） |
| 界面 | Streamlit |

## 项目结构

```
ai_knowledge_base/
├── app.py              # Streamlit 网页界面
├── crawler.py          # HN 爬虫
├── embedder.py         # 分块、向量、搜索、分类
├── database.py         # 数据库建表 + CRUD
├── config.py           # 配置中心
├── requirements.txt    # 依赖清单
├── .env                # API Key（不上传）
└── knowledge_base.db   # SQLite 数据库（不上传）
```
