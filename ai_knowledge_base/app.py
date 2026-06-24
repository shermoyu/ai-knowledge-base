import os
os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

import streamlit as st
from database import get_connection, init_db, get_all_articles, get_article_count
from crawler import crawl_and_store_hn
from embedder import classify_articles, search

# 页面设置
st.set_page_config(page_title="AI 知识库", page_icon="", layout="wide")
st.title(" AI 知识库助手")
st.markdown("自动爬取 Hacker News AI 文章，基于向量搜索的 RAG 问答系统")

# 初始化
conn = get_connection()
init_db()

# 侧边栏
st.sidebar.markdown("### 数据库统计")
st.sidebar.markdown(f"文章数：{get_article_count(conn)} 篇")

st.sidebar.markdown("---")
st.sidebar.markdown("### 使用说明")
st.sidebar.markdown("1. 先去「设置」爬取文章")
st.sidebar.markdown("2. 去「问答」提问")
st.sidebar.markdown("3. 去「浏览」查看文章")

# 三个标签页
tab1, tab2, tab3 = st.tabs([" 浏览文章", "  AI 问答", "⚙️ 设置"])

# ===== 标签页 1：浏览 =====
with tab1:
    st.subheader("已爬取的文章")
    
    source = st.selectbox("按来源过滤", ["全部", "hackernews"])
    source_map = {"全部": None, "hackernews": "hackernews"}
    articles = get_all_articles(conn, source=source_map[source])
    
    if not articles:
        st.info("暂无文章，请先去「设置」爬取")
    else:
        for a in articles[:50]:
            with st.expander(f"[{a['source']}] {a['title']}"):
                st.markdown(f"**链接：** [{a['url']}]({a['url']})")
                st.markdown(f"**时间：** {a['published_at'] or '未知'}")
                if a['summary']:
                    st.markdown(f"**摘要：** {a['summary'][:200]}")

# ===== 标签页 3：设置 =====
with tab3:
    st.subheader("爬取管理")
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button(" 爬取 Hacker News"):
            with st.spinner("爬取中..."):
                n = crawl_and_store_hn(30)
            st.success(f"新增 {n} 篇文章")
            st.rerun()
    
    with col2:
        if st.button(" 分类文章"):
            with st.spinner("分类中..."):
                classify_articles(conn)
            st.success("分类完成")
            st.rerun()

# ===== 标签页 2：问答 =====
with tab2:
    st.subheader("基于知识库提问")
    
    question = st.text_input("输入你的问题：", placeholder="例如：什么是 agent？")
    
    if st.button(" 提问") and question:
        with st.spinner("搜索知识库..."):
            results = search(conn, question, top_k=5)
        
        if not results:
            st.warning("没找到相关内容")
        else:
            st.markdown("### 相关文章")
            for sim, row in results:
                st.markdown(f"- [{row['title']}]({row['url']})  _相似度: {sim:.2f}_")
            
            # ★ 新增：调 DeepSeek 回答
            context = "\n\n".join([
                f"来源: {r[1]['title']}\n{r[1]['content']}"
                for _, r in results
            ])
            
            with st.spinner("AI 思考中..."):
                from openai import OpenAI
                from config import DEEPSEEK_API_KEY, DEEPSEEK_BASE_URL
                client = OpenAI(api_key=DEEPSEEK_API_KEY, base_url=DEEPSEEK_BASE_URL)
                resp = client.chat.completions.create(
                    model="deepseek-chat",
                    messages=[
                        {"role": "system", "content": "你是一个AI知识库助手。根据提供的资料回答问题，注明来源。如果资料不够，就说不知道。"},
                        {"role": "user", "content": f"资料：\n{context}\n\n问题：{question}"}
                    ],
                    temperature=0.3
                )
                answer = resp.choices[0].message.content
            
            st.markdown("### 回答")
            st.write(answer)
