import os
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI

# ==============================
# 初期設定
# ==============================
st.set_page_config(
    page_title="Text Rescue AI",
    layout="centered"
)

st.title("Text Rescue AI")
st.write("ここから始めます")

# ==============================
# .env 読み込み
# ==============================
load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    st.error("APIキーが読み込めませんでした（.env を確認してください）")
    st.stop()

client = OpenAI(api_key=api_key)

# ==============================
# 料金設定（円換算・例）
# ==============================
INPUT_PRICE_PER_1K = 0.45
OUTPUT_PRICE_PER_1K = 0.60

# ==============================
# トークン・料金概算
# ==============================
def estimate_tokens(text: str) -> int:
    """
    日本語は 1文字 ≒ 1トークンの超概算
    """
    return len(text)

def estimate_cost(input_tokens: int, output_tokens: int) -> float:
    return (
        input_tokens / 1000 * INPUT_PRICE_PER_1K
        + output_tokens / 1000 * OUTPUT_PRICE_PER_1K
    )

# ==============================
# ユーザー入力
# ==============================
user_text = st.text_area(
    "文章を入力してください（複数行OK）",
    height=200
)

if user_text:
    st.subheader("入力された文章：")
    st.text(user_text)

    st.write(f"文字数: {len(user_text)}")

# ==============================
# プロンプト設計
# ==============================
system_prompt = """
あなたは有能な日本語ビジネス文書編集AIです。
あなたの役割は「要約」ではありません。

・文章の行数や情報量は原則として維持する
・感情的・冗長・回りくどい表現を整理する
・50代管理職がストレスなく読める構造に整形する
・事実関係やニュアンスは削除・改変しない
"""

def build_user_prompt(text: str) -> str:
    return f"""
次の文章を、全文を保持したまま、
管理職向けに読みやすく整形してください。

【原文】
{text}
"""

# ==============================
# 見積もり表示
# ==============================
if user_text:
    estimated_input_tokens = (
        estimate_tokens(system_prompt)
        + estimate_tokens(build_user_prompt(user_text))
    )

    estimated_output_tokens = int(len(user_text) * 0.8)

    estimated_cost = estimate_cost(
        estimated_input_tokens,
        estimated_output_tokens
    )

    st.divider()
    st.subheader("見積もり（課金なし）")
    st.write(f"推定トークン数: {estimated_input_tokens + estimated_output_tokens}")
    st.write(f"推定料金: {estimated_cost:.3f} 円")
    st.caption("※全文整形を前提とした現実的な概算です")

    # ==============================
    # 実行ボタン
    # ==============================
    if st.button("この金額で実行する"):
        with st.spinner("AIが文章を整形しています…"):
            response = client.responses.create(
                model="gpt-4.1-mini",
                input=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": build_user_prompt(user_text)},
                ]
            )

        usage = response.usage
        actual_cost = estimate_cost(
            usage.input_tokens,
            usage.output_tokens
        )

        st.divider()
        st.subheader("整形後文章")
        st.text(response.output_text)

        st.divider()
        st.subheader("実行結果（課金あり）")
        st.write(f"入力トークン数: {usage.input_tokens}")
        st.write(f"出力トークン数: {usage.output_tokens}")
        st.write(f"合計トークン数: {usage.total_tokens}")
        st.write(f"実測料金: {actual_cost:.3f} 円")
