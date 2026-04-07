import requests
import json
import sys

def ask(question):
    # 1. 配置信息 - 替换成你朋友给你的信息 !!!
    API_KEY = "530e16de84634c96b1cc9b3e3d4dad65.ftWnj6Z3Jauk5iP8"  # 替换：把你朋友的API Key粘贴在这里，注意保留引号

    # 智谱AI官方的API地址 (99% 的可能性就是这个)
    API_URL = "https://open.bigmodel.cn/api/paas/v4/chat/completions"

    # 2. 准备请求头 (Headers) 和请求体 (Body)
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {API_KEY}"  # 这里使用了你的API Key
    }

    # 发送给智谱官方模型的数据，必须遵循这个格式
    payload = {
        "model": "glm-4",  # 他买的可能是 glm-4, glm-3-turbo, 可以问他确认一下
        "messages": [
            {"role": "user", "content": str(question)}  # 这是你要问的问题
        ]
    }

    # 3. 尝试发送请求并获取响应
    try:
        print("正在发送请求到智谱AI官方模型...")    
        response = requests.post(url=API_URL, headers=headers, data=json.dumps(payload))
        
        # 检查请求是否成功
        if response.status_code == 200:
            print("✅ 请求成功！")
            # 解析返回的JSON数据
            result = response.json()
            # 提取并打印模型的回复内容 (注意：智谱API的返回结构是这个)
            model_reply = result['choices'][0]['message']['content']
            print("\n模型的回复：")
            print("-" * 50)
            print(model_reply)
            print("-" * 50)
            
            # (可选) 打印本次消耗的Token数量，帮他监控费用
            print(f"本次请求消耗的Token数量: {result.get('usage', {})}")
            
        else:
            print(f"❌ 请求失败！状态码: {response.status_code}")
            print("错误信息:", response.text)

    except requests.exceptions.RequestException as e:
        print(f"❌ 网络请求出错: {e}")
    except json.JSONDecodeError as e:
        print(f"❌ 解析响应结果出错: {e}")
    except KeyError as e:
        print(f"❌ 在响应数据中找不到预期的字段 {e}，完整的响应是：")
        print(response.text)


if __name__ == '__main__':
    if len(sys.argv) > 1:
        question = sys.argv[1]
        ask(question)
    else:
from pysr import PySRRegressor
import numpy as np

# 准备数据
X = np.array(q).reshape(-1, 1)
y = np.array(R)

# 运行符号回归
model = PySRRegressor(
    niterations=100,
    binary_operators=["+", "-", "*", "/"],
    unary_operators=["sqrt","cbrt"],
    model_selection="best",
    elementwise_loss="loss(x, y) = (x - y)^2",
    verbosity=True
)

# 训练模型
model.fit(X, y)

# 查看最佳公式
print("最佳公式:", model.sympy())

# 预测
y_pred = model.predict(X)

# 评估和可视化
from sklearn.metrics import r2_score
r2 = r2_score(y, y_pred)
print(f"R² Score: {r2:.4f}")