import feedparser
import json

FEEDS_FILE = "feeds.json"

def load_feeds_from_file():
    """
    JSONファイルからフィードのリストを読み込む
    """
    try:
        with open(FEEDS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}

# ★★★ ここを修正しました ★★★
# num_articles という引数を追加し、デフォルト値を5に設定
def fetch_news(num_articles: int = 5):
    """
    RSSフィードから最新ニュースの記事タイトルとリンクを取得する
    """
    FEEDS = load_feeds_from_file()
    if not FEEDS:
        print("フィードが登録されていません。")
        return []

    all_articles = []
    print("ニュースの取得を開始...")
    
    USER_AGENT = "Mozilla/5.0"

    for name, url in FEEDS.items():
        try:
            feed = feedparser.parse(url, agent=USER_AGENT)
            # ★★★ ここを修正しました ★★★
            # 固定の[:5]ではなく、引数で受け取った件数でスライスする
            for entry in feed.entries[:num_articles]:
                all_articles.append({
                    "source": name,
                    "title": entry.title,
                    "link": entry.link
                })
            # ★★★ ここを修正しました ★★★
            # 実際に取得できた件数を表示するように変更
            fetched_count = len(feed.entries[:num_articles])
            print(f"✅ {name} から {fetched_count} 件の記事を取得しました。")
        except Exception as e:
            print(f"❌ {name} の取得中にエラーが発生しました: {e}")

    print(f"\n合計 {len(all_articles)} 件の記事を取得しました。")
    return all_articles