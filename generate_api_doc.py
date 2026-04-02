from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from docx.shared import Pt


def set_font(doc: Document, name: str = "Microsoft YaHei", size_pt: int = 11) -> None:
    style = doc.styles["Normal"]
    style.font.name = name
    style._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    style.font.size = Pt(size_pt)


def main() -> None:
    base_url = "http://127.0.0.1:5175"

    doc = Document()
    set_font(doc)

    doc.add_heading("在线祭祀系统 API 接口调用文档（按当前后端实现）", level=1)
    doc.add_paragraph(f"Base URL：{base_url}")

    doc.add_heading("统一响应格式", level=2)
    doc.add_paragraph('成功：{ "code": 0, "msg": "success", "data": {} }')
    doc.add_paragraph('失败：{ "code": 1, "msg": "错误说明" }')
    doc.add_paragraph("说明：当前实现多数情况下 HTTP 状态码仍为 200，请以前端/调用方判断 body.code。")

    doc.add_heading("接口列表", level=2)

    p = doc.add_paragraph()
    p.add_run("1. GET /").bold = True
    doc.add_paragraph("说明：连通性测试，返回 HTML。")

    p = doc.add_paragraph()
    p.add_run("2. POST /api/register").bold = True
    doc.add_paragraph("Body(JSON)：name, id_card, password")
    doc.add_paragraph('成功：{ "code": 0, "msg": "注册成功", "data": {} }')
    doc.add_paragraph("失败：请求必须为JSON / 参数不完整 / 该身份证已注册 / 数据库错误 / 数据库未初始化")

    p = doc.add_paragraph()
    p.add_run("3. POST /api/login").bold = True
    doc.add_paragraph("Body(JSON)：id_card, password")
    doc.add_paragraph('成功：{ "code": 0, "msg": "success", "data": { "user_id": 1, "name": "张三" } }')
    doc.add_paragraph("失败：账号或密码错误 / 参数不完整 / 请求必须为JSON / 系统异常 / 数据库未初始化")

    p = doc.add_paragraph()
    p.add_run("4. GET /api/families").bold = True
    doc.add_paragraph("Query：user_id（必填，来自登录返回 data.user_id）")
    doc.add_paragraph("返回 data[]：id（family_id）, name, generation, grave_id")

    p = doc.add_paragraph()
    p.add_run("5. GET /api/grave/<grave_id>").bold = True
    doc.add_paragraph("说明：墓地详情（推荐）。grave_id 对应 grave.id，也等于 family.grave_id。")
    doc.add_paragraph("返回：grave_id, photo, address")

    p = doc.add_paragraph()
    p.add_run("6. GET /api/family/<grave_id>").bold = True
    doc.add_paragraph("说明：兼容旧路径，返回与 /api/grave/<grave_id> 一致。")

    p = doc.add_paragraph()
    p.add_run("7. POST /api/flower").bold = True
    doc.add_paragraph("Body(JSON)：family_id（必填，来自 /api/families 返回的 id）")
    doc.add_paragraph('成功：{ "code": 0, "msg": "献花成功", "data": {} }')
    doc.add_paragraph("失败：缺少 family_id / 数据不存在 / 请求必须为JSON / 数据库未初始化")

    doc.add_heading("推荐调用逻辑（流程）", level=2)
    steps = [
        "注册（可选）：POST /api/register",
        "登录：POST /api/login -> 保存 data.user_id",
        "拉取亲属列表：GET /api/families?user_id=<user_id>",
        "点击某个亲属：读取该项的 grave_id",
        "查墓地详情：GET /api/grave/<grave_id> -> 得到 photo/address",
        f"显示图片：用 Base URL + photo 去请求静态资源，例如：{base_url}/static/...",
        "献花（可选）：POST /api/flower（传 family_id=亲属列表里的 id）",
    ]
    for s in steps:
        doc.add_paragraph(s, style="List Number")

    doc.add_heading("字段对照（避免混淆）", level=2)
    rows = [
        ("user_id", "users.id（登录返回）", "用于 /api/families?user_id="),
        ("family_id", "family.id（亲属主键）", "用于 /api/flower 的 family_id"),
        ("grave_id", "grave.id（墓地主键）", "用于 /api/grave/<grave_id>；也在 /api/families 返回"),
    ]
    table = doc.add_table(rows=1, cols=3)
    hdr = table.rows[0].cells
    hdr[0].text = "字段"
    hdr[1].text = "含义"
    hdr[2].text = "用途"
    for a, b, c in rows:
        r = table.add_row().cells
        r[0].text = a
        r[1].text = b
        r[2].text = c

    out = Path(__file__).resolve().parent / "接口调用文档_当前实现.docx"
    doc.save(out)
    print(str(out))


if __name__ == "__main__":
    main()

