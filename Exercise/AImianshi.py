import re
from dotenv import load_dotenv
load_dotenv()
from fastapi import FastAPI
from pydantic import BaseModel
import os
from openai import OpenAI
app = FastAPI()
# 在文件顶部初始化客户端（只初始化一次）
client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com"
)
# 用 Pydantic 定义请求体：用户传什么给你
class QuestionRequest(BaseModel):
    job_title: str        # 岗位名称
    num_questions: int = 5 # 要几道题，默认5道

# 用 Pydantic 定义响应体：你返回什么给用户
class QuestionResponse(BaseModel):
    job_title: str
    questions: list[str]


def call_deepseek(job_title: str, num_questions: int) -> list[str]:
    """调用 DeepSeek 生成面试题，返回题目列表"""
    prompt = f"请为'{job_title}'岗位生成{num_questions}个面试题。要求：1. 题目有针对性 2. 包含技术题和行为题 3. 直接返回题目与答案，不要编号以外的任何额外内容 4、一并给出答案。"

    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system",
             "content": "你是一个资深的HR面试官，擅长根据不同岗位设计面试问题。你的回答只包含面试题本身，每题占一行。"},
            {"role": "user", "content": prompt}
        ],
        stream=False
    )
    content = response.choices[0].message.content
    print(f"========== DeepSeek 原始返回 ==========")
    print(content)
    print(f"========================================")

    questions = [q.strip() for q in content.split("\n") if q.strip()]
    print(f"解析出的题目数量：{len(questions)}")
    # 解析返回内容，按行分割成列表
    content = response.choices[0].message.content
    # 用正则按“题目数字”拆分
    # 匹配 "题目1：", "题目2：" 等
    blocks = re.split(r'(?=题目\d+：)', content)

    qa_pairs = []
    for block in blocks:
        block = block.strip()
        if not block:
            continue
        # block 像这样： "题目1：xxx\n参考答案1：yyy"
        qa_pairs.append(block)
        if len(qa_pairs) == num_questions:
            break

    return qa_pairs
@app.post("/ai/generate_questions", response_model=QuestionResponse)
def generate_questions(request: QuestionRequest):
    # 先不调 AI，返回模拟数据
    questions = call_deepseek(request.job_title, request.num_questions)

    return QuestionResponse(
        job_title=request.job_title,
        questions=questions
    )