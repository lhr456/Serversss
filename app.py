import os
import traceback

from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.middleware.proxy_fix import ProxyFix
from werkzeug.serving import WSGIRequestHandler

# 尝试导入数据库类
try:
    from db import DB
except ImportError:
    print("❌ 错误: 找不到 db.py 文件")
    DB = None

# 静态资源：与 app.py 同级的 static/（如 /static/网上祭祀/...）
_APP_ROOT = os.path.dirname(os.path.abspath(__file__))
app = Flask(__name__, static_folder=os.path.join(_APP_ROOT, "static"), static_url_path="/static")

# ==========================================
# ✅ 彻底解除限制：允许任意 Host 和 代理
# ==========================================
# 信任代理发送的所有头部，这能解决 Cpolar 转发导致的 400 错误
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_port=1)

# 允许任意来源的跨域请求 (Origins="*")
# 这样无论你的前端是在 localhost、192.168 还是 cpolar 域名下，都能调通
CORS(app, resources={r"/*": {"origins": "*"}})

# 初始化数据库
db = DB() if DB else None


def ok(data=None, msg="success"):
    return jsonify({"code": 0, "msg": msg, "data": {} if data is None else data})


def fail(msg="error", data=None):
    payload = {"code": 1, "msg": msg}
    if data is not None:
        payload["data"] = data
    return jsonify(payload)


def grave_payload(gid: int):
    """按 grave 主键查 photo / address，供 /api/family 与 /api/grave 共用。"""
    if db is None:
        return None, fail("数据库未初始化")
    row = db.query_one("SELECT id, photo, address FROM grave WHERE id=%s", (gid,))
    if not row:
        return None, fail("数据不存在")
    return ok({"grave_id": row[0], "photo": row[1], "address": row[2]}, "success"), None


# ======================
# 首页：测试连通性
# ======================
@app.route("/", methods=["GET"])
def home():
    # 打印当前访问的主机名，方便你观察
    print(f">>> [访问日志] Host: {request.host} | Remote IP: {request.remote_addr}")
    return "<h1>Clouds Memories 后端全开放模式 ✔</h1><p>已取消所有 Host 限制</p>"


# ======================
# 1️⃣ 注册
# ======================
@app.route("/api/register", methods=["POST"])
def register():
    if db is None:
        return fail("数据库未初始化")

    data = request.get_json(force=True, silent=True)
    if not data:
        return fail("请求必须为JSON")

    name, id_card, password = data.get("name"), data.get("id_card"), data.get("password")
    if not all([name, id_card, password]):
        return fail("参数不完整")

    try:
        if db.query_one("SELECT id FROM users WHERE id_card=%s", (id_card,)):
            return fail("该身份证已注册")

        db.execute("INSERT INTO users (name, id_card, password) VALUES (%s,%s,%s)", (name, id_card, password))
        return ok({}, "注册成功")
    except Exception as e:
        traceback.print_exc()
        return fail(f"数据库错误: {str(e)}")


# ======================
# 2️⃣ 登录
# ======================
@app.route("/api/login", methods=["POST"])
def login():
    if db is None:
        return fail("数据库未初始化")

    try:
        data = request.get_json(force=True, silent=True)
        if not data:
            return fail("请求必须为JSON")

        id_card, password = data.get("id_card"), data.get("password")
        if not id_card or not password:
            return fail("参数不完整")

        user = db.query_one("SELECT id, name, password FROM users WHERE id_card=%s", (id_card,))
        if not user or str(password) != str(user[2]):
            return fail("账号或密码错误")

        return ok({"user_id": user[0], "name": user[1]}, "success")
    except Exception as e:
        traceback.print_exc()
        return fail("系统异常")


# ======================
# 3️⃣ 亲属列表 & 4️⃣ 详情 & 5️⃣ 献花
# ======================
@app.route("/api/families", methods=["GET"])
def families():
    if db is None:
        return fail("数据库未初始化")

    uid = request.args.get("user_id")
    if not uid:
        return fail("缺少 user_id")
    rows = db.query_all(
        "SELECT id, name, generation, grave_id FROM family WHERE user_id=%s ORDER BY generation ASC, id ASC", (uid,)
    )
    return ok([{"id": r[0], "name": r[1], "generation": r[2], "grave_id": r[3]} for r in rows], "success")


@app.route("/api/family/<int:gid>", methods=["GET"])
def family_detail(gid):
    # 兼容旧路径：路径参数为 grave.id（与 family.grave_id 一致）
    payload, err = grave_payload(gid)
    return err if err else payload


@app.route("/api/grave/<int:gid>", methods=["GET"])
def grave_detail(gid):
    """语义化墓地详情：与 /api/family/<grave_id> 返回一致。"""
    payload, err = grave_payload(gid)
    return err if err else payload


@app.route("/api/flower", methods=["POST"])
def flower():
    if db is None:
        return fail("数据库未初始化")

    data = request.get_json(force=True, silent=True)
    if not data:
        return fail("请求必须为JSON")

    family_id = data.get("family_id")
    if not family_id:
        return fail("缺少 family_id")

    exists = db.query_one("SELECT id FROM family WHERE id=%s", (family_id,))
    if not exists:
        return fail("数据不存在")

    return ok({}, "献花成功")


# ==========================================
# 🚀 启动服务
# ==========================================
if __name__ == "__main__":
    # 使用 HTTP/1.1 保证最大的兼容性
    WSGIRequestHandler.protocol_version = "HTTP/1.1"

    # threaded=True 允许并发请求，防止一个请求卡死导致全站崩溃
    app.run(host="0.0.0.0", port=5175, debug=True, threaded=True)