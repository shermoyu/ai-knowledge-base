import os
from dotenv import load_dotenv

load_dotenv()

# ===== DeepSeek API =====
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY","")
DEEPSEEK_BASE_URL = "https://api.deepseek.com"

# ===== 数据库 =====
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),"knowledge_base.db")

# ===== 爬虫设置 =====
HN_MAX_RESULTS = 15     # 每次爬取 HN 最多取多少篇
ARXIV_MAX_RESULTS = 5    # 每次爬取 ArXiv 最多取多少篇

# ===== 向量设置 =====
MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"
CHUNK_SIZE = 500          # 每块多少字
CHUNK_OVERLAP = 50        # 块之间重叠多少字（避免切断语义）
TOP_K_RESULTS = 5         # 搜索时返回前几个最相似的结果

# ===== 类别定义（用向量分类） =====
CATEGORIES = {
    "agent": "AI agents, multi-agent systems, tool calling, autonomous decision making",
    "llm": "Large language models, training, inference, prompting, alignment",
    "multimodal": "Computer vision, image and audio generation, multimodal learning",
    "reasoning": "Chain-of-thought, problem solving, planning, RAG, retrieval",
    "application": "AI products, tools, frameworks, real-world deployment, startups",
}