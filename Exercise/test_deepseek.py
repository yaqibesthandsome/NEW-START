from dotenv import load_dotenv
load_dotenv()  # 加载 .env 文件中的环境变量
import os
from openai import OpenAI

# 从环境变量读取 API Key（安全）
client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),  # 你的 API Key
    base_url="https://api.deepseek.com"      # DeepSeek 的地址
)

response = client.chat.completions.create(
    model="deepseek-chat",
    messages=[
        {"role": "system", "content": "你是一个专业的面试官。"},
        {"role": "user", "content": "请为 Python 开发工程师生成 3 个面试题。"}
    ],
    stream=False
)

print(response.choices[0].message.content)