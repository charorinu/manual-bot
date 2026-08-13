import streamlit as st
import boto3

# 1. 設定情報の定義
KNOWLEDGE_BASE_ID = "8IPVYBEBUV"
AWS_REGION = "us-east-1"
# 推論プロファイル（USリージョン共通）を使用した指定
MODEL_ARN = "us.anthropic.claude-sonnet-4-6"

# 2. 画面のデザイン設定
st.set_page_config(page_title="社内マニュアルAIアシスタント", page_icon="📖", layout="centered")
st.title("📖 社内マニュアルAIアシスタント")
st.write("アップロードされた社内マニュアルの内容に基づいて、正確な回答を行います。")

# 会話履歴のリセットボタン
if st.button("会話履歴をリセット"):
    st.session_state.messages = []
    if "session_id" in st.session_state:
        del st.session_state.session_id

# 3. AWS接続機能の初期化
if "bedrock_agent_runtime" not in st.session_state:
    st.session_state.bedrock_agent_runtime = boto3.client(
        service_name="bedrock-agent-runtime",
        region_name=AWS_REGION
    )

# 4. 会話履歴の管理
if "messages" not in st.session_state:
    st.session_state.messages = []

# 過去の会話を表示
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

# 5. ユーザーからの入力処理とAIの応答
if prompt := st.chat_input("調べたい業務手順や質問を入力してください..."):
    # ユーザーの入力を画面に表示して履歴に追加
    with st.chat_message("user"):
        st.write(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    # AIの回答を生成して表示
    with st.chat_message("assistant"):
        with st.spinner("回答を生成中..."):
            try:
                # RetrieveAndGenerate APIのリクエストパラメータ構築
                request_params = {
                    "input": {"text": prompt},
                    "retrieveAndGenerateConfiguration": {
                        "type": "KNOWLEDGE_BASE",
                        "knowledgeBaseConfiguration": {
                            "knowledgeBaseId": KNOWLEDGE_BASE_ID,
                            "modelArn": MODEL_ARN
                        }
                    }
                }

                # 継続した会話の場合はセッションIDを付与
                if "session_id" in st.session_state:
                    request_params["sessionId"] = st.session_state.session_id

                # Bedrockへのリクエスト送信
                response = st.session_state.bedrock_agent_runtime.retrieve_and_generate(**request_params)
                
                # 回答テキストの抽出
                output_text = response["output"]["text"]
                st.write(output_text)
                
                # 会話履歴にアシスタントの回答を追加
                st.session_state.messages.append({"role": "assistant", "content": output_text})

                # 次回の会話用にセッションIDを保持
                if "sessionId" in response:
                    st.session_state.session_id = response["sessionId"]

            except Exception as e:
                st.error(f"システムとの通信中に予期せぬエラーが発生しました: {e}")