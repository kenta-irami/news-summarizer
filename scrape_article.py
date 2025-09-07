# scrape_article.py

import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse
from newspaper import Article, Config

def get_article_text(url: str) -> str:
    """
    URLのドメインを判別し、最適な方法で本文を抽出する
    """
    domain = urlparse(url).netloc

    try:
        # サイトごとに特化した抽出ロジックを呼び出す
        if "techcrunch.com" in domain:
            return _scrape_with_bs4(url, 'div.wp-block-post-content')
        elif "zenn.dev" in domain:
            return _scrape_with_bs4(url, 'div.zenn-article__content')
        elif "qiita.com" in domain:
            return _scrape_with_bs4(url, 'div.it-MdContent')
        elif "publickey1.jp" in domain:
            return _scrape_with_bs4(url, 'div.articleBody')
        else:
            # 上記以外のサイト(Google News経由など)はnewspaper3kで汎用的に抽出
            return _scrape_with_newspaper(url)
    except Exception as e:
        return f"記事全体の抽出処理中に予期せぬエラーが発生しました: {e}"

def _scrape_with_bs4(url: str, selector: str) -> str:
    """
    BeautifulSoupとCSSセレクタで本文を抽出する
    """
    headers = {'User-Agent': 'Mozilla/5.0'}
    response = requests.get(url, headers=headers, timeout=15)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, 'html.parser')
    article_body = soup.select_one(selector)
    if article_body:
        return article_body.get_text(separator='\n', strip=True)
    else:
        # セレクタで見つからない場合はnewspaper3kにフォールバック
        return _scrape_with_newspaper(url)

def _scrape_with_newspaper(url: str) -> str:
    """
    newspaper3kを使って汎用的に本文を抽出する
    """
    config = Config()
    config.browser_user_agent = 'Mozilla/5.0'
    article = Article(url, config=config, language='ja')
    article.download()
    article.parse()
    return article.text

# テスト実行
if __name__ == '__main__':
    test_urls = {
        "TechCrunch": "https://techcrunch.com/2025/09/06/why-is-an-amazon-backed-ai-startup-making-orson-welles-fan-fiction/",
        "Zenn": "https://zenn.dev/karaage0703/articles/06984d121652c0",
        "Qiita": "https://qiita.com/GushiKen/items/3358a2fbb71615f79269"
    }
    for name, url in test_urls.items():
        print(f"--- ✅ {name} のテスト ---")
        text = get_article_text(url)
        print(text[:200] + "...\n")