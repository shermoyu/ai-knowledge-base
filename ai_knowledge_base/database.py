import sqlite3
from config import DB_PATH

def init_db():
    """创建所有表"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    c.execute("""CREATE TABLE IF NOT EXISTS categories (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE,
        description TEXT
    )""")
    
    c.execute("""CREATE TABLE IF NOT EXISTS articles (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        source TEXT NOT NULL,
        title TEXT NOT NULL,
        url TEXT NOT NULL UNIQUE,
        summary TEXT,
        published_at TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )""")
    
    c.execute("""CREATE TABLE IF NOT EXISTS article_categories (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        article_id INTEGER NOT NULL,
        category_id INTEGER NOT NULL,
        score REAL DEFAULT 0.0,
        FOREIGN KEY (article_id) REFERENCES articles(id) ON DELETE CASCADE,
        FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE CASCADE
    )""")

    c.execute("""CREATE TABLE IF NOT EXISTS chunks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        article_id INTEGER NOT NULL,
        chunk_index INTEGER NOT NULL,
        content TEXT NOT NULL,
        embedding BLOB,
        FOREIGN KEY (article_id) REFERENCES articles(id) ON DELETE CASCADE
    )""")

    
    conn.commit()
    conn.close()
    
def get_connection():
    """获取数据库连接"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def save_article(conn, article_data):
    """保存一篇文章，如果URL重复就忽略
    article_data: {"source": "", "title": "", "url": "", "summary": "", "published_at": ""}
    返回: 新插入的文章ID，如果已存在返回 None
    """
    try:
        c = conn.cursor()
        c.execute("""INSERT INTO articles (source, title, url, summary, published_at)
                     VALUES (?, ?, ?, ?, ?)""",
                     (article_data["source"], article_data["title"],
                   article_data["url"], article_data["summary"],
                   article_data["published_at"]))
        conn.commit()
        return c.lastrowid  # 返回刚插入的 ID
    except sqlite3.IntegrityError:
        return None  # URL 重复，跳过

def get_all_articles(conn, source=None):
    """获取文章列表，可选按来源过滤"""
    c = conn.cursor()
    if source:
        c.execute("""SELECT id, source, title, url, summary, published_at, created_at
                     FROM articles WHERE source = ? ORDER BY published_at DESC""", (source,))
    else:
        c.execute("""SELECT id, source, title, url, summary, published_at, created_at
                     FROM articles ORDER BY published_at DESC""")
    return c.fetchall()


def get_article_count(conn):
    """返回文章总数"""
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM articles")
    return c.fetchone()[0]



if __name__ == "__main__":
    init_db()
    print("数据库初始化成功！")

def save_chunk(conn, article_id, chunk_index, content, embedding_bytes):
    """保存一个文本块"""
    c = conn.cursor()
    c.execute("""INSERT INTO chunks (article_id, chunk_index, content, embedding)
                 VALUES (?, ?, ?, ?)""",
              (article_id, chunk_index, content, embedding_bytes))


def get_chunks_by_article(conn, article_id):
    """获取一篇文章的所有分块"""
    c = conn.cursor()
    c.execute("""SELECT id, chunk_index, content, embedding
                 FROM chunks WHERE article_id = ? ORDER BY chunk_index""",
              (article_id,))
    return c.fetchall()

def init_categories(conn):
    """把 config.py 里的 5 个类别写入 categories 表"""
    from config import CATEGORIES
    c = conn.cursor()
    for name, desc in CATEGORIES.items():
        c.execute("INSERT OR IGNORE INTO categories (name, description) VALUES (?, ?)",
                  (name, desc))
    conn.commit()
