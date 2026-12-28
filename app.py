#!/usr/bin/env python3
"""واجهة بسيطة: اكتب وصف الماب، تتولد ملفاتها وتنزّلها.
بتشتغل لوحدها أول ما Codespaces يفتح على بورت 8000. من غير أي مكتبات خارجية.
"""
import html, re
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, quote
from ai_local import generate_from_description

ROOT = Path(__file__).parent
PAGE = """<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>مولّد مابات روبلوكس</title>
<style>body{font-family:system-ui,sans-serif;background:#10131a;color:#eee;margin:0;padding:20px}
.card{max-width:560px;margin:auto;background:#1a1f2b;border-radius:16px;padding:24px}
h1{font-size:22px;margin:0 0 8px}p{color:#aab;line-height:1.7}
textarea,input{width:100%;box-sizing:border-box;background:#0d1017;color:#eee;border:1px solid #333;
border-radius:10px;padding:12px;font-size:16px;margin:8px 0}
button{width:100%;background:#2ea86a;color:#fff;border:0;border-radius:10px;padding:14px;
font-size:17px;font-weight:700;cursor:pointer}
a.dl{display:block;text-align:center;background:#2b6cb0;color:#fff;text-decoration:none;
border-radius:10px;padding:14px;margin-top:12px;font-weight:700}
.note{font-size:13px;color:#889}</style></head><body><div class="card">
<h1>مولّد مابات روبلوكس</h1>
<p>اكتب وصف الماب بالعربي، وهيتولد ملف جاهز تفتحه في Ro-Studio على تليفونك.
مثال: «جزيرة كبيرة فيها نخل وكوخ بالليل» أو «مدينة فيها شوارع ومباني».</p>
<form method="post">
<label>وصف الماب</label>
<textarea name="description" rows="3" required placeholder="اكتب الوصف هنا...">{desc}</textarea>
<label>اسم الماب (إنجليزي)</label>
<input name="name" value="{name}" pattern="[A-Za-z0-9_-]+">
<button type="submit">ولّد الماب</button>
</form>
{result}
<p class="note">ملحوظة صريحة: Roblox Studio نفسه برنامج ويندوز ومش بيشتغل كواجهة
جوه Codespaces اللينكس. هنا الملفات بتتبني، وانت تفتحها وتعدّل عليها في Ro-Studio على التليفون.</p>
</div></body></html>"""

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send_page(self, desc="", name="MyMap", result=""):
        body = (PAGE.replace("{desc}", html.escape(desc))
                    .replace("{name}", html.escape(name))
                    .replace("{result}", result)).encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path.startswith("/download/"):
            name = re.sub(r"[^A-Za-z0-9_-]", "", self.path.split("/download/")[1])
            f = ROOT / "output" / name / f"{name}.rbxlx"
            if name and f.exists():
                data = f.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "application/octet-stream")
                self.send_header("Content-Disposition", f'attachment; filename="{name}.rbxlx"')
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
                return
            self.send_error(404)
            return
        self.send_page()

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        form = parse_qs(self.rfile.read(length).decode("utf-8", "ignore"))
        desc = (form.get("description") or [""])[0].strip()
        name = re.sub(r"[^A-Za-z0-9_-]", "", (form.get("name") or ["MyMap"])[0]) or "MyMap"
        if not desc:
            self.send_page(desc, name, "<p>اكتب وصف الأول.</p>")
            return
        info = generate_from_description(desc, name, ROOT / "output")
        when = "ليل" if info["night"] else "غروب" if info["sunset"] else "نهار"
        result = (f"<p>اتولدت الماب: قالب <b>{info['template']}</b>، {info['parts']} جزء، {when}.</p>"
                  f'<a class="dl" href="/download/{quote(name)}">نزّل {name}.rbxlx</a>')
        self.send_page(desc, name, result)

if __name__ == "__main__":
    print("Map generator UI on http://localhost:8000")
    HTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
