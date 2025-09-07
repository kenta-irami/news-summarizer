import os
import google.generativeai as genai
from dotenv import load_dotenv
import streamlit as st # Streamlitをインポート

# .envファイルはローカル開発でのみ使用
load_dotenv()

def summarize_with_gemini(article_text: str) -> str:
    """
    Gemini APIを使って記事の本文を日本語で要約する
    """
    try:
        # ★★★ ここを修正しました ★★★
        # Streamlit CloudのSecretsを優先的に読み込み、なければ.envファイルを参照
        if 'GEMINI_API_KEY' in st.secrets:
            gemini_api_key = st.secrets["GEMINI_API_KEY"]
            print("Loaded API key from Streamlit secrets.")
        else:
            gemini_api_key = os.getenv("GEMINI_API_KEY")
            print("Loaded API key from .env file.")

        if not gemini_api_key:
            return "エラー: GEMINI_API_KEYが設定されていません。"
        
        genai.configure(api_key=gemini_api_key)

        model = genai.GenerativeModel('gemini-1.5-flash')

        prompt = f"""
        以下の英語の記事を、日本のビジネスパーソン向けに300字程度の日本語で要約してください。
        重要な専門用語は残しつつ、結論を先に述べる構成でお願いします。

        ---
        {article_text}
        ---
        """

        response = model.generate_content(prompt)
        return response.text

    except Exception as e:
        return f"Gemini APIでの要約中にエラーが発生しました: {e}"

# (if __name__ == '__main__': の部分は変更なし)
# ...