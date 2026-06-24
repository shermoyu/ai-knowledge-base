import numpy as np
from sentence_transformers import SentenceTransformer
from config import MODEL_NAME, CHUNK_SIZE, CHUNK_OVERLAP, TOP_K_RESULTS
from database import get_connection, save_chunk
import os
os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

def load_model():
    """加载 embedding 模型（只加载一次，后面复用）"""
    return SentenceTransformer(MODEL_NAME)

def chunk_text(text, chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP):
    """把长文本切成块，块之间加重叠避免切断语义"""
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunks.append(text[start:end])
        if end == len(text):
            break
        start = end - overlap
    return chunks

def chunk_and_store(article_id,text):
    """把一篇文章分块、算向量、存入 chunks 表"""
    model = load_model()
    chunks = chunk_text(text)

    conn = get_connection()
    c = conn.cursor()

    for i,chunk in enumerate(chunks):
        vec = model.encode(chunk)
        embedding_bytes = vec.astype(np.float32).tobytes()
        c.execute("""INSERT INTO chunks (article_id, chunk_index, content, embedding)
                     VALUES (?, ?, ?, ?)""",
                  (article_id, i, chunk, embedding_bytes))
    
    conn.commit()
    conn.close()

def search(conn, query, top_k=TOP_K_RESULTS):
    """搜索最相关的文本块"""
    model = load_model()
    query_vec = model.encode(query)  # 把问题算成向量
    
    # 从数据库查出所有块
    c = conn.cursor()
    c.execute("""SELECT c.id, c.content, c.embedding, c.article_id,
                        a.title, a.url, a.source
                 FROM chunks c
                 JOIN articles a ON c.article_id = a.id""")
    rows = c.fetchall()
    
    # 逐个算相似度
    results = []
    for row in rows:
        emb = np.frombuffer(row["embedding"], dtype=np.float32)
        sim = np.dot(emb, query_vec) / (np.linalg.norm(emb) * np.linalg.norm(query_vec))
        results.append((sim, row))
    
    # 按相似度排序，取前 top_k
    results.sort(key=lambda x: x[0], reverse=True)
    return results[:top_k]

def classify_articles(conn):
    """把所有未分类的文章打上类别标签"""
    model = load_model()

    # 1. 读出所有类别和它们的描述
    c = conn.cursor()
    c.execute("SELECT id,name,description FROM categories")
    categories = c.fetchall()

    # 2. 把每个类别的描述算成向量（只算一次)
    cat_vectors = {}
    for cat in categories:
        cat_vectors[cat["id"]] = model.encode(cat["description"])
    
    # 3. 找出还没分类的文章
    c.execute("""SELECT a.id, a.title, a.summary
                 FROM articles a
                 WHERE a.id NOT IN (
                     SELECT DISTINCT article_id FROM article_categories
                 )""")
    articles = c.fetchall()
    
    if not articles:
        print("所有文章都已分类")
        return
    
    # 4. 逐一分类
    for article in articles:
        text = article["title"] + " " + (article["summary"] or "")
        article_vec = model.encode(text)
        
        for cat_id, cat_vec in cat_vectors.items():
            sim = np.dot(article_vec, cat_vec) / (
                np.linalg.norm(article_vec) * np.linalg.norm(cat_vec)
            )
            if sim > 0.3: 
                c.execute("""INSERT OR IGNORE INTO article_categories
                             (article_id, category_id, score) VALUES (?, ?, ?)""",
                          (article["id"], cat_id, float(sim)))
        
        print(f"  分类完成: {article['title'][:40]}...")
    
    conn.commit()
    print(f"共分类 {len(articles)} 篇文章")
