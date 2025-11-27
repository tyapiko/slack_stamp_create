"""
Slack スタンプ生成アプリ
Streamlit を使用したWebアプリケーション
"""
import streamlit as st
from stamp_generator import StampGenerator
from datetime import datetime
import os


def main():
    """メイン関数"""

    # ページ設定
    st.set_page_config(
        page_title="Slackスタンプジェネレーター",
        page_icon="🎨",
        layout="centered"
    )

    # タイトル
    st.title("🎨 Slackスタンプジェネレーター")
    st.markdown("テキストを入力して、きれいなSlackスタンプを作成しましょう!")

    # スタンプジェネレーターを初期化
    generator = StampGenerator()

    # サイドバー
    st.sidebar.header("⚙️ 設定")

    # カラーパレット選択
    color_options = ["ランダム"] + [f"カラー {i+1}" for i in range(generator.get_color_palette_count())]
    color_option = st.sidebar.selectbox(
        "カラーパレット",
        color_options,
        index=0
    )

    # カラーインデックスを取得
    if color_option == "ランダム":
        color_index = None
    else:
        color_index = int(color_option.split()[1]) - 1

    # カラープレビュー
    st.sidebar.markdown("### カラープレビュー")
    if color_index is not None:
        palette = generator.COLOR_PALETTES[color_index]
        st.sidebar.markdown(
            f"""
            <div style="
                background-color: rgb{palette['bg']};
                color: rgb{palette['text']};
                border: 3px solid rgb{palette['border']};
                padding: 20px;
                border-radius: 10px;
                text-align: center;
                font-weight: bold;
                font-size: 18px;
            ">サンプル</div>
            """,
            unsafe_allow_html=True
        )

    # メインコンテンツ
    st.markdown("---")

    # テキスト入力
    text_input = st.text_area(
        "スタンプに表示するテキスト",
        placeholder="例: 健康第一\n改行する場合は Enter キーを押してください",
        max_chars=50,
        height=100,
        help="テキストを入力してください。Enterキーで改行できます。"
    )

    # 生成ボタン
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        generate_button = st.button("🎨 スタンプを生成", width="stretch", type="primary")

    # スタンプ生成
    if generate_button:
        if not text_input:
            st.warning("⚠️ テキストを入力してください")
        else:
            try:
                # プログレスバー表示
                with st.spinner("スタンプを生成中..."):
                    # スタンプ画像を生成
                    image_data = generator.generate(text_input, color_index)

                # 成功メッセージ
                st.success("✅ スタンプが生成されました!")

                # 画像を表示
                st.image(image_data, caption=f"スタンプ: {text_input.replace(chr(10), ' ')}", width="stretch")

                # ダウンロードボタン
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                # ファイル名から改行と特殊文字を除去
                safe_text = text_input.replace('\n', '_').replace('\\n', '_')[:20]
                filename = f"slack_stamp_{safe_text}_{timestamp}.png"

                st.download_button(
                    label="⬇️ スタンプをダウンロード",
                    data=image_data,
                    file_name=filename,
                    mime="image/png",
                    width="stretch"
                )

            except Exception as e:
                st.error(f"❌ エラーが発生しました: {str(e)}")

    # フッター
    st.markdown("---")
    st.markdown(
        """
        ### 📝 使い方
        1. サイドバーでカラーパレットを選択（またはランダム）
        2. テキスト入力欄にスタンプのテキストを入力
           - **改行したい場合**: Enterキーを押して改行できます（例: 健康[Enter]第一）
           - **自動改行**: 改行しない場合は自動的に改行されます
        3. 「スタンプを生成」ボタンをクリック
        4. 生成されたスタンプをダウンロード

        ### 💡 Tips
        - 短いテキスト（2〜4文字）が見栄えが良いです
        - 改行を使うことで好きな位置で改行できます
        - 長いテキストは自動的に改行されます
        - Slackスタンプの推奨サイズ(512x512px)で生成されます
        """
    )

    # サンプル表示
    with st.expander("🎨 カラーパレット一覧"):
        st.markdown("以下のカラーパレットから選択できます:")

        cols = st.columns(4)
        for i in range(generator.get_color_palette_count()):
            palette = generator.COLOR_PALETTES[i]
            with cols[i % 4]:
                st.markdown(
                    f"""
                    <div style="
                        background-color: rgb{palette['bg']};
                        color: rgb{palette['text']};
                        border: 3px solid rgb{palette['border']};
                        padding: 15px;
                        border-radius: 10px;
                        text-align: center;
                        font-weight: bold;
                        margin-bottom: 10px;
                    ">カラー {i+1}</div>
                    """,
                    unsafe_allow_html=True
                )


if __name__ == "__main__":
    main()
