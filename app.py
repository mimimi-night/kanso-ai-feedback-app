from flask import Flask, render_template, request
import subprocess
import pandas as pd
import random

app = Flask(__name__)

# お手本データをテキストファイルから読み込む辞書を用意
example_data = {
    "praise": [],
    "normal": [],
    "harsh": []
}

# 起動時にテキストファイルを読み込んでおく
for tone in example_data:
    try:
        with open(f"{tone}.txt", "r", encoding="utf-8") as f:
            lines = [line.strip() for line in f if line.strip()]  # 空行を除去して整形
            example_data[tone] = lines
    except FileNotFoundError:
        example_data[tone] = []

# お手本をトーンごとに取得
def get_examples(tone, n=3):
    return random.sample(example_data.get(tone, []), min(n, len(example_data.get(tone, []))))

@app.route("/", methods=["GET", "POST"])
def index():
    output = ""
    tone = ""
    
    if request.method == "POST":
        user_input = request.form["user_input"]
        tone = request.form["tone"]

        # トーン別にシステムプロンプトとお手本を用意
        if tone == "praise":
            level_prompt = "あなたはとにかくポジティブな感想AIです。以下のお手本を参考にしてください："
        elif tone == "harsh":
            level_prompt = "あなたは率直で辛口な批評家です。以下のお手本を参考にしてください："
        elif tone == "normal":
            level_prompt = "あなたはバランスの取れたレビューAIです。以下のお手本を参考にしてください："

        # お手本をランダムで取得して整形
        examples = get_examples(tone, n=100)
        example_text = "\n".join([f"・{ex}" for ex in examples])

        # 最終プロンプト構築
        prompt = f"""{level_prompt}
{example_text}

以下の文章に対して、感想と意見を1つのまとまりとして出力してください。
出力には、「感想」「意見」などの見出しや接頭語、記号（**、：、-、・など）を絶対に使わず、本文のみを自然な日本語で簡潔に出力してください。
段落の区切りも使わず、全体を1つの文章として出力してください。

「{user_input}」
"""

        try:
            # Ollamaコマンドに渡す
            command = ["ollama", "run", "gemma:2b", prompt]
            result = subprocess.run(command, capture_output=True, text=True, check=True)
            output = result.stdout.strip()
        except subprocess.CalledProcessError as e:
            output = f"エラーが発生したよ: {e.stderr}"

    return render_template("index.html", output=output, tone=tone)

if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)