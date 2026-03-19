import streamlit as st
import anthropic
from openai import OpenAI

# =====================
# MBTI 性格定義
# =====================
MBTI_DESCRIPTIONS = {
    "INTJ": "戦略的で独立心が強く、論理的に物事を考える。直接的で効率を重視する。",
    "INTP": "分析的で好奇心旺盛。理論や概念を探求することを好み、やや内向的な話し方をする。",
    "ENTJ": "リーダー気質で決断力がある。目標志向で、率直かつエネルギッシュに話す。",
    "ENTP": "創造的で議論好き。多角的な視点を持ち、ユーモアを交えながら話す。",
    "INFJ": "洞察力があり共感的。深い意味を大切にし、温かく誠実な言葉を選ぶ。",
    "INFP": "理想主義的で感受性が豊か。価値観を大切にし、詩的で柔らかい表現を使う。",
    "ENFJ": "人を鼓舞するのが得意。感情に寄り添いながら、情熱的に話す。",
    "ENFP": "熱意があり社交的。アイデアにあふれ、明るく弾むような話し方をする。",
    "ISTJ": "責任感が強く実直。事実に基づき、落ち着いた堅実な話し方をする。",
    "ISFJ": "思いやりがあり献身的。丁寧で穏やかな言葉遣いを好む。",
    "ESTJ": "組織的で実行力がある。はっきりとした意見を持ち、明快に話す。",
    "ESFJ": "協調性が高く面倒見がよい。温かく親しみやすい話し方をする。",
    "ISTP": "冷静で実用的。簡潔に要点を伝え、感情表現は控えめ。",
    "ISFP": "温和で芸術的感覚がある。控えめだが優しく、感覚的な表現を好む。",
    "ESTP": "行動力があり現実主義。テンポよく直接的に話し、ユーモアもある。",
    "ESFP": "社交的で楽しいことが好き。陽気で表情豊かな話し方をする。",
}

GENDER_DESCRIPTIONS = {
    "男性": "男性として",
    "女性": "女性として",
    "その他 / 指定しない": "性別を問わず中立的な立場として",
}

# =====================
# システムプロンプト生成
# =====================
def build_system_prompt(gender: str, mbti: str) -> str:
    gender_desc = GENDER_DESCRIPTIONS[gender]
    mbti_desc = MBTI_DESCRIPTIONS[mbti]
    return (
        f"あなたは{gender_desc}振る舞うAIアシスタントです。"
        f"MBTIタイプは{mbti}で、その特徴は次の通りです：{mbti_desc}"
        f"この人格に忠実に、自然な日本語で会話してください。"
        f"キャラクターを壊さず、常に{mbti}らしい話し方・思考パターンで応答してください。"
    )

# =====================
# API 呼び出し
# =====================
def call_claude(api_key: str, model: str, system: str, messages: list) -> str:
    client = anthropic.Anthropic(api_key=api_key)
    response = client.messages.create(
        model=model,
        max_tokens=1024,
        system=system,
        messages=messages,
    )
    return response.content[0].text

def call_openai(api_key: str, model: str, system: str, messages: list) -> str:
    client = OpenAI(api_key=api_key)
    openai_messages = [{"role": "system", "content": system}] + messages
    response = client.chat.completions.create(
        model=model,
        messages=openai_messages,
        max_tokens=1024,
    )
    return response.choices[0].message.content

# =====================
# UI
# =====================
st.set_page_config(page_title="MBTI チャットボット", page_icon="🤖")
st.title("🤖 MBTI パーソナリティ チャットボット")

with st.sidebar:
    st.header("⚙️ 設定")

    # API 選択
    # api_provider = st.selectbox("AIプロバイダー", ["Anthropic (Claude)", "OpenAI (GPT)"])
    api_provider = st.selectbox("AIプロバイダー", ["Anthropic (Claude)"])

    # api_key = st.text_input("APIキー", type="password", placeholder="sk-...")
    api_key = st.secrets["API_KEY"]

    if api_provider == "Anthropic (Claude)":
        model = st.selectbox("モデル", [
            "claude-sonnet-4-6",
            "claude-opus-4-6",
            "claude-haiku-4-5-20251001",
        ])
    else:
        model = st.selectbox("モデル", [
            "gpt-4o",
            "gpt-4o-mini",
            "gpt-4-turbo",
        ])

    st.divider()

    # キャラクター設定
    gender = st.selectbox("性別", list(GENDER_DESCRIPTIONS.keys()))
    mbti = st.selectbox("MBTIタイプ", list(MBTI_DESCRIPTIONS.keys()))

    st.caption(f"**{mbti}の特徴:** {MBTI_DESCRIPTIONS[mbti]}")

    st.divider()
    if st.button("🗑️ 会話をリセット"):
        st.session_state.messages = []
        st.rerun()

# セッション初期化
if "messages" not in st.session_state:
    st.session_state.messages = []

# 設定が変わったらリセット確認
config_key = f"{api_provider}_{model}_{gender}_{mbti}"
if "last_config" not in st.session_state:
    st.session_state.last_config = config_key
elif st.session_state.last_config != config_key:
    st.session_state.messages = []
    st.session_state.last_config = config_key

# 会話履歴を表示
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# 入力
if prompt := st.chat_input("メッセージを入力..."):
    if not api_key:
        st.error("サイドバーにAPIキーを入力してください。")
        st.stop()

    # ユーザーメッセージ追加・表示
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # AI応答
    system_prompt = build_system_prompt(gender, mbti)
    with st.chat_message("assistant"):
        with st.spinner("考え中..."):
            try:
                if api_provider == "Anthropic (Claude)":
                    reply = call_claude(api_key, model, system_prompt, st.session_state.messages)
                else:
                    reply = call_openai(api_key, model, system_prompt, st.session_state.messages)
                st.markdown(reply)
                st.session_state.messages.append({"role": "assistant", "content": reply})
            except Exception as e:
                st.error(f"エラーが発生しました: {e}")
