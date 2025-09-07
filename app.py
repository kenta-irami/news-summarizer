import streamlit as st
import json
import time
from get_news import fetch_news
from scrape_article import get_article_text
from summarize_article import summarize_with_gemini

FEEDS_FILE = "feeds.json"

# --- Helper Functions for Feed Management ---
def load_feeds():
    try:
        with open(FEEDS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

def save_feeds(feeds):
    with open(FEEDS_FILE, "w", encoding="utf-8") as f:
        json.dump(feeds, f, indent=4, ensure_ascii=False)

# --- Main App Logic ---
# ★★★ ここを修正しました ★★★
# get_summarized_newsもnum_articlesを引数で受け取るように変更
@st.cache_data(ttl=3600)
def get_summarized_news(num_articles: int):
    summarized_articles = []
    # ★★★ ここを修正しました ★★★
    # fetch_newsに関数に件数を渡す
    articles = fetch_news(num_articles=num_articles)
    if not articles:
        return []
    
    # 処理中の記事数を表示するためのプレースホルダー
    progress_text = "要約処理を開始します..."
    progress_bar = st.progress(0, text=progress_text)
    
    for i, article in enumerate(articles):
        # プログレスバーを更新
        progress_text = f"要約中 ({i+1}/{len(articles)}): {article['title'][:30]}..."
        progress_bar.progress((i + 1) / len(articles), text=progress_text)

        original_text = get_article_text(article['link'])
        if "失敗" in original_text or "エラー" in original_text or len(original_text) < 100:
            continue
        summary = summarize_with_gemini(original_text)
        if "エラー" in summary:
            continue
        summarized_articles.append({
            "source": article['source'],
            "title": article['title'],
            "link": article['link'],
            "summary": summary
        })
        time.sleep(1)
        
    progress_bar.empty() # 処理完了後にプログレスバーを消す
    return summarized_articles

# --- UI Layout ---
st.set_page_config(page_title="AI News Summarizer", layout="wide")
st.title("🤖 AI News Summarizer")

# --- Sidebar for Feed Management & Settings ---
with st.sidebar:
    st.header("⚙️ 設定")
    # ★★★ ここを追加しました ★★★
    # 記事取得数を指定する数値入力欄
    num_to_fetch = st.number_input(
        "各フィードから取得する記事数", 
        min_value=1, 
        max_value=10, 
        value=3, # デフォルト値を3に変更
        help="各ニュースソースから何件の記事を取得するかを指定します。(1〜10件)"
    )

    st.divider()
    st.header("📰 RSSフィード管理")
    
    feeds = load_feeds()
    # (フィード管理のUI部分は変更なし) ...
    # ...
    if not feeds:
        st.info("フィードが登録されていません。")
    for name, url in feeds.items():
        col1, col2 = st.columns([4, 1])
        with col1:
            st.text(name)
            st.caption(url)
        with col2:
            if st.button("削除", key=f"delete_{name}"):
                del feeds[name]
                save_feeds(feeds)
                st.rerun()
    st.divider()
    with st.form("add_feed_form", clear_on_submit=True):
        st.subheader("新しいフィードを追加")
        new_feed_name = st.text_input("フィード名")
        new_feed_url = st.text_input("フィードURL")
        submitted = st.form_submit_button("追加")
        if submitted and new_feed_name and new_feed_url:
            feeds[new_feed_name] = new_feed_url
            save_feeds(feeds)
            st.rerun()

# --- Main Content Area ---
if st.button("最新ニュースを取得＆要約"):
    # ★★★ ここを修正しました ★★★
    # get_summarized_newsにサイドバーで指定した件数を渡す
    summaries = get_summarized_news(num_articles=num_to_fetch)
    
    if not summaries:
        st.warning("要約できる新しいニュースが見つかりませんでした。")
    else:
        st.success(f"{len(summaries)}件のニュースを要約しました！")
        
        for item in summaries:
            with st.expander(f"【{item['source']}】 {item['title']}"):
                st.markdown(f"**要約:**\n{item['summary']}")
                st.markdown(f"[原文を読む]({item['link']})")
else:
    st.info("サイドバーで設定を行い、ボタンを押して最新ニュースの要約を取得しましょう。")