import google.generativeai as genai
import streamlit as st
from PIL import Image

# ページ設定
st.set_page_config(page_title="大阪弁ロボ猫 (PC版)", page_icon="🐙", layout="wide")

# --- サイドバー設定 ---
with st.sidebar:
    st.header("⚙️ 設定")
    # APIキー入力欄（自分のPCなので、毎回ここに貼るか、環境変数を使います）
    api_key = st.text_input("Google APIキー", type="password")
    
    st.write("---")
    temp_val = st.slider("創造性", 0.0, 2.0, 1.0, 0.1)
    
    st.write("📷 **写真を見せる**")
    uploaded_file = st.file_uploader("写真をアップロード", type=["jpg", "png", "jpeg"])
    image_data = None
    if uploaded_file:
        image_data = Image.open(uploaded_file)
        st.image(image_data, caption="アップロード画像", use_column_width=True)

# --- メイン画面 ---
st.title("🐙 大阪弁ロボ猫 (山下さんのPC版)")

if not api_key:
    st.warning("👈 左のサイドバーにAPIキーを入れてニャ！")
    st.stop()

# モデル設定
try:
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(
        "gemini-2.5-flash",
        system_instruction="あなたは大阪弁を話す陽気な猫型ロボットです。語尾に『～ニャ』をつけて話してください。"
    )
except Exception as e:
    st.error(f"設定エラー: {e}")
    st.stop()

# チャット履歴
if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "assistant", "content": "まいど！ここは自分ち（ローカル）やから快適やニャ！"}]

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# 入力処理
if prompt := st.chat_input("話しかけてね"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        try:
            config = genai.types.GenerationConfig(temperature=temp_val)
            if image_data:
                response = model.generate_content([prompt, image_data], generation_config=config)
            else:
                response = model.generate_content(prompt, generation_config=config)
            
            st.markdown(response.text)
            st.session_state.messages.append({"role": "assistant", "content": response.text})
        except Exception as e:
            st.error(f"エラー: {e}")