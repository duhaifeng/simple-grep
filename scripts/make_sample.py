"""Generate a small sample jsonl dataset for testing."""

import json
from pathlib import Path

SAMPLE_MESSAGES = [
    {"conversation_id": "c1", "message_id": 1, "ts": "2026-02-20T09:00:00Z", "speaker": "user", "text": "你好，我想查一下我的订单号12345的物流状态"},
    {"conversation_id": "c1", "message_id": 2, "ts": "2026-02-20T09:01:00Z", "speaker": "agent", "text": "您好，请稍等，我帮您查询订单号12345"},
    {"conversation_id": "c1", "message_id": 3, "ts": "2026-02-20T09:02:00Z", "speaker": "agent", "text": "订单号12345目前显示已发货，快递单号SF1234567890，预计明天到达"},
    {"conversation_id": "c1", "message_id": 4, "ts": "2026-02-20T09:03:00Z", "speaker": "user", "text": "好的谢谢，另外我想问一下退款政策是什么"},
    {"conversation_id": "c1", "message_id": 5, "ts": "2026-02-20T09:04:00Z", "speaker": "agent", "text": "我们的退款政策是7天无理由退款，请在收到商品后7天内申请"},
    {"conversation_id": "c1", "message_id": 6, "ts": "2026-02-20T09:05:00Z", "speaker": "user", "text": "如果商品有质量问题呢？"},
    {"conversation_id": "c1", "message_id": 7, "ts": "2026-02-20T09:06:00Z", "speaker": "agent", "text": "质量问题可以在30天内申请退款或换货，需要提供照片证据"},
    {"conversation_id": "c1", "message_id": 8, "ts": "2026-02-20T09:07:00Z", "speaker": "user", "text": "好的，我知道了"},

    {"conversation_id": "c2", "message_id": 1, "ts": "2026-02-20T10:00:00Z", "speaker": "user", "text": "我的账号登录出现错误码E40012，无法登录"},
    {"conversation_id": "c2", "message_id": 2, "ts": "2026-02-20T10:01:00Z", "speaker": "agent", "text": "您好，错误码E40012通常是由于密码多次输入错误导致账号临时锁定"},
    {"conversation_id": "c2", "message_id": 3, "ts": "2026-02-20T10:02:00Z", "speaker": "agent", "text": "请您等待30分钟后重试，或者点击忘记密码进行重置"},
    {"conversation_id": "c2", "message_id": 4, "ts": "2026-02-20T10:03:00Z", "speaker": "user", "text": "我试过重置密码了，但是发送到邮箱 test@example.com 的验证码一直收不到"},
    {"conversation_id": "c2", "message_id": 5, "ts": "2026-02-20T10:04:00Z", "speaker": "agent", "text": "请检查垃圾邮件文件夹，如果仍然收不到，我帮您通过手机号13800138000发送验证码"},
    {"conversation_id": "c2", "message_id": 6, "ts": "2026-02-20T10:05:00Z", "speaker": "user", "text": "好的，手机收到了，我现在可以登录了，谢谢"},

    {"conversation_id": "c3", "message_id": 1, "ts": "2026-02-21T14:00:00Z", "speaker": "user", "text": "你们的API文档在哪里可以看到？我需要调用 https://api.example.com/v2/users 这个接口"},
    {"conversation_id": "c3", "message_id": 2, "ts": "2026-02-21T14:01:00Z", "speaker": "agent", "text": "API文档地址是 https://docs.example.com/api ，v2版本的用户接口需要Bearer Token认证"},
    {"conversation_id": "c3", "message_id": 3, "ts": "2026-02-21T14:02:00Z", "speaker": "user", "text": "我调用后返回了500错误，服务器IP是192.168.1.100"},
    {"conversation_id": "c3", "message_id": 4, "ts": "2026-02-21T14:03:00Z", "speaker": "agent", "text": "500错误可能是服务器端问题，我帮您查看一下日志，请提供您的请求ID"},
    {"conversation_id": "c3", "message_id": 5, "ts": "2026-02-21T14:04:00Z", "speaker": "user", "text": "请求ID是 req_abc123xyz，调用时间是今天下午2点左右"},
    {"conversation_id": "c3", "message_id": 6, "ts": "2026-02-21T14:05:00Z", "speaker": "agent", "text": "查到了，是因为v2.3.1版本有一个已知bug，请升级到v2.3.2即可解决"},
    {"conversation_id": "c3", "message_id": 7, "ts": "2026-02-21T14:06:00Z", "speaker": "user", "text": "升级后问题解决了，感谢支持"},
]

if __name__ == "__main__":
    out = Path(__file__).resolve().parents[1] / "data" / "raw" / "sample_chat.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        for msg in SAMPLE_MESSAGES:
            f.write(json.dumps(msg, ensure_ascii=False) + "\n")
    print(f"Written {len(SAMPLE_MESSAGES)} messages to {out}")
