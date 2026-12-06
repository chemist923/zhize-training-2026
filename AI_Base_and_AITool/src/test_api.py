# 这是一个测试 DeepSeek API 连通性的最简脚本
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com"
)

response = client.chat.completions.create(
    model="deepseek-chat",
    messages=[{"role": "user", "content": "你好，测试一下连通性"}]
)
print(response.choices[0].message.content)
