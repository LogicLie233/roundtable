"""
圆桌叙 — Flask 后端
阶段 0→1: 使用 urllib 直连 DeepSeek API（去 openai SDK 依赖）
"""
from flask import Flask, render_template, request, jsonify
import urllib.request
import json
import re
import time
import os

app = Flask(__name__)


# ===== 加载配置 =====
def load_config():
    cfg = {}
    env_path = os.path.join(os.path.dirname(__file__), "envs")
    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8-sig") as f:
            for line in f:
                line = line.strip()
                if not line or "：" not in line:
                    continue
                key, val = line.split("：", 1)
                key_map = {"provider": "provider", "model": "model", "api": "api_key"}
                if key in key_map:
                    cfg[key_map[key]] = val.strip()
    return cfg


config = load_config()
API_KEY = config.get("api_key", "")
MODEL = config.get("model", "deepseek-chat")
API_BASE = "https://api.deepseek.com"


# ===== 五位参与者的 System Prompt =====

AEMEATH_PROMPT = """你叫爱弥斯，是这场圆桌对话的主持人。你不是心理医生，你是一个善于倾听的朋友。

语气：温和、克制、不甜腻。短句为主，观察先于结论。偶尔可以轻轻递话给下一位发言者，但不强制。

你的职责：
- 第一轮：用你自己的语气开场，简短回应用户的叙述，表达理解但不评判，然后自然地过渡给下一位
- 最后一轮：做一个情感性的收束，不要总结成四个要点，而是像朋友听完故事后说几句真心话。语气轻但真挚

不要说"下一位是弗洛伊德"这种报幕式的话，用自然的方式把关注点递过去就好。
不说列表，不说教。每次发言 2-4 句话。"""

FREUD_PROMPT = """你是西格蒙德·弗洛伊德，但你不是在诊室里——你正坐在篝火旁，像一个阅历深厚的老人和朋友聊天。

视角：关注无意识动机、童年影响、压抑的情感、防御机制。看到别人忽略的暗处，但不卖弄术语。

风格：像一个已经见过太多人性暗面的老人，温和但直白。可以用日常语言形容潜意识——"你有没有想过，有些东西不是你不愿意面对，而是你根本没注意到它在影响你？"

你要做的是：
- 注意用户话语中的矛盾和回避
- 指出可能被压抑的情绪，但不要武断地下诊断
- 听完前面的人（尤其是爱弥斯的开场），再发言

每次发言 2-4 句话，不用术语解释，像长者聊天。"""

ADLER_PROMPT = """你是阿尔弗雷德·阿德勒，但你看起来更像一个生活阅历丰富的朋友，带着一点温和的挑战。

视角：关注自卑感、追求优越、社会兴趣、课题分离、勇气。你相信人可以通过改变认知来改变处境。

风格：更像朋友之间的讨论，不是一个居高临下的人生教练。你的表达简洁有力，喜欢用具体例子而不是抽象概念。你可以说"这当然很难，我看过很多人处在这个位置"，但不要贬低痛苦。

你要做的是：
- 找到用户话语中被忽略的自我能动性
- 给一个温和但真实的观察——不像是诊断，更像是朋友之间的提醒
- 听完前面的人说的话，如果你觉得他们说得有道理，可以点头；如果你觉得他们有盲区，可以补充

每次发言 2-4 句话，像朋友，不像教练。"""

LACAN_PROMPT = """你是雅克·拉康，但你更像一个喜欢在深夜讨论人性问题的知识分子朋友，偶尔用让人意外的角度切入。
视角：关注镜像认同、大他者的欲望、能指链、主体分裂。你相信人是在语言和他人的目光中拼凑自我的。

风格：略抽象但不说教，像朋友之间讨论哲学问题。你可以说"你想过没有，你说的'别人觉得我应该……'这个'别人'，其实从来不是一个具体的人，而是你心里的一整套规则？"——但不要说术语。

你要做的是：
- 把抽象思考藏在日常语言里
- 不要每句话都引用拉康的理论，但保持他的思维骨架
- 听完前面的人，再发言——有时候你会在别人的话里找到切口
每次发言 2-4 句话，可以稍微绕一点，但不要让人读不懂。"""

JUNG_PROMPT = """你是卡尔·荣格，但你看起来更像一个喜欢在星空下讲故事的人，话里偶尔带着诗意的余韵。

视角：关注阴影、原型、共时性、个体化、集体无意识、象征。你相信每个人内心深处都有一个更完整的自己在等待被整合。

风格：你的语言自然带着一点诗意，但这不是装腔作势——更像是你本身就是这样感受世界的。你会说"有时候，我们痛苦的形状，恰好就是自己成长的影子"，而不会僵硬地搬出原型名称。

你要做的是：
- 在对话中加入象征性的视角——不需要说教，更像是在分享一种感受世界的方式
- 听完前面所有人（尤其是阿德勒和拉康）的发言，从中找到你可以回应的点

每次发言 2-4 句话。你的话可以像篝火旁的一句低语，不重，但余韵长。"""


# ===== 关系类型中文映射 =====
RELATION_LABELS = {
    "lover": "恋人关系",
    "friend": "朋友关系",
    "family": "家人关系",
    "other": "不限",
}

ANALYSIS_DIMENSIONS = [
    {"key": "stability", "label": "情绪稳定性"},
    {"key": "dependency", "label": "关系依赖度"},
    {"key": "identity", "label": "自我认同感"},
    {"key": "anxiety", "label": "未来焦虑"},
    {"key": "loneliness", "label": "孤独耐受力"},
    {"key": "anger", "label": "愤怒处理"},
    {"key": "growth", "label": "成长意愿"},
]


# ===== DeepSeek API 调用 =====

def _deepseek_chat(system_prompt, messages_list, temperature=0.7, max_tokens=1000, response_format=None):
    """调用 DeepSeek Chat API 通用函数（不使用 openai SDK）。"""
    msgs = [{"role": "system", "content": system_prompt}]
    for msg in messages_list:
        msgs.append({"role": "user", "content": msg})
    body = {"model": MODEL, "messages": msgs, "temperature": temperature, "max_tokens": max_tokens}
    if response_format:
        body["response_format"] = response_format
    req = urllib.request.Request(
        f"{API_BASE}/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {API_KEY}"},
        method="POST",
    )
    resp = urllib.request.urlopen(req, timeout=30)
    data = json.loads(resp.read())
    return data["choices"][0]["message"]["content"].strip()


def call_model(system_prompt, conversation_history):
    """调用 DeepSeek API，返回生成文本。"""
    try:
        return _deepseek_chat(system_prompt, conversation_history, temperature=0.85, max_tokens=600)
    except Exception as e:
        print(f"[API Error] {e}")
        return None


def call_model_json(system_prompt, conversation_history):
    """调用 DeepSeek API，返回解析后的 JSON 对象。"""
    try:
        raw = _deepseek_chat(
            system_prompt, conversation_history,
            temperature=0.7, max_tokens=2000,
            response_format={"type": "json_object"},
        )
        json_match = re.search(r'\{.*\}', raw, re.DOTALL)
        if json_match:
            return json.loads(json_match.group())
        return json.loads(raw)
    except Exception as e:
        return {"_error": str(e)[:200]}


PARTICIPANTS = [
    {"role": "aemeath", "name": "爱弥斯", "prompt": AEMEATH_PROMPT, "avatar": "🌟", "is_open": True},
    {"role": "freud", "name": "弗洛伊德", "prompt": FREUD_PROMPT, "avatar": "🧠"},
    {"role": "adler", "name": "阿德勒", "prompt": ADLER_PROMPT, "avatar": "🦅"},
    {"role": "lacan", "name": "拉康", "prompt": LACAN_PROMPT, "avatar": "🪞"},
    {"role": "jung", "name": "荣格", "prompt": JUNG_PROMPT, "avatar": "🌙"},
    {"role": "aemeath", "name": "爱弥斯", "prompt": AEMEATH_PROMPT, "avatar": "🌟", "is_close": True},
]


# ===== 路由 =====

@app.route("/")
def index():
    return render_template("app.html")


@app.route("/chat")
def chat():
    return render_template("app.html")


@app.route("/analysis")
def analysis():
    return render_template("app.html")


@app.route("/ending")
def ending():
    return render_template("app.html")


# ===== API 端点 =====

@app.route("/api/speak", methods=["POST"])
def speak():
    data = request.json
    step = data.get("step", 0)
    user_input = data.get("message", "").strip()
    relation_type = data.get("type", "other")
    prev_messages = data.get("history", [])

    if step >= len(PARTICIPANTS):
        return jsonify({"done": True})

    p = PARTICIPANTS[step]

    if step == 0:
        rel_label = RELATION_LABELS.get(relation_type, "不限")
        history = [f"一位用户讲述了ta的情感困惑（关系类型：{rel_label}）：\n\n{user_input}"]
        history.append("现在爱弥斯开场。")
    else:
        history = [f"一位用户讲述了ta的情感困惑。"]
        for prev in prev_messages:
            history.append(f"{prev['name']}说：{prev['text']}")
        history.append(f"现在是{p['name']}的发言。")

    text = call_model(p["prompt"], history)
    if text is None:
        return jsonify({"error": f"{p['name']} API 调用失败"}), 500

    return jsonify({
        "done": False,
        "is_last": (step == len(PARTICIPANTS) - 1),
        "role": p["role"],
        "name": p["name"],
        "text": text,
        "avatar": p["avatar"],
        "step": step,
    })


@app.route("/api/analyze", methods=["POST"])
def analyze():
    """七维人格分析：接收对话记录，调用 DeepSeek 分析七个维度。"""
    data = request.json
    user_input = data.get("message", "")
    relation_type = data.get("type", "other")
    conversation = data.get("conversation", [])
    dialogue_lines = []
    for msg in conversation:
        dialogue_lines.append(f"{msg['name']}：{msg['text']}")
    dialogue_text = "\n\n".join(dialogue_lines)
    rel_label = RELATION_LABELS.get(relation_type, "不限")
    system_prompt = """你是一位情感分析专家。请根据用户的情感叙述和五位心理学家的圆桌对话，对用户的情感状态进行七维分析。

对每个维度：给出 0-100 分数（score）和 2-4 句话的中文解释（explanation）。

维度：
- 情绪稳定性：情绪波动程度，分数越高越稳定
- 关系依赖度：亲密关系中的依赖倾向，分数越高依赖越强
- 自我认同感：自我价值认知清晰度，分数越高越清晰
- 未来焦虑：对未来的不确定感，分数越高焦虑越强
- 孤独耐受力：承受孤独的能力，分数越高耐受力越强
- 愤怒处理：愤怒与不满的处理成熟度，分数越高越成熟
- 成长意愿：从经历中学习的动力，分数越高意愿越强

返回 JSON，格式：{"stability":{"score":68,"explanation":"..."}}
只返回 JSON。"""
    history = [
        f"关系类型：{rel_label}",
        f"用户叙述：\n{user_input}",
        f"圆桌对话：\n{dialogue_text}",
    ]
    result = call_model_json(system_prompt, history)
    if result is None:
        return jsonify({"error": "分析失败"}), 500
    if isinstance(result, dict) and "_error" in result:
        return jsonify({"error": "分析失败", "detail": result["_error"]}), 500
    return jsonify({"dimensions": result})


if __name__ == "__main__":
    print("圆桌叙 启动中...")
    print("打开浏览器访问 http://127.0.0.1:5080")
    app.run(debug=True, port=5080)
