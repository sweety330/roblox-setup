#!/usr/bin/env bash
# تجهيز تلقائي أول ما Codespaces يفتح:
# وكيل برمجة (OpenCode) + أدوات Rojo/Luau + ماب تجريبي.
# الوكيل بيقرأ AGENTS.md ويفهم المشروع ويبني المابات بالوصف،
# ومولّد القوالب generate_map.py أداة في إيده.
set -u
cd "$(dirname "$0")/.."

# 1) وكيل البرمجة OpenCode (يقدر يدخل الملفات ويفحص ويعدّل)
if ! command -v opencode >/dev/null 2>&1; then
  curl -fsSL https://opencode.ai/install | bash || true
  export PATH="$HOME/.opencode/bin:$PATH"
fi

# 2) Aider اختياري (محتاج مفتاح API مجاني من المستخدم في Secrets)
pip install --quiet aider-chat || true

# 3) أدوات روبلوكس + ماب تجريبي يثبت إن المولّد شغال
bash scripts/install-tools.sh || true
python3 generate_map.py --template city --name DemoCity || true

echo ""
echo "=================================================="
echo " جاهز! اكتب في الترمينال:  opencode"
echo " وبعدين اكتب وصف الماب بالعربي، زي:"
echo "   اعمل جزيرة كبيرة فيها نخل وكوخ بالليل"
echo " الوكيل هيفحص الملفات ويبني الماب ويجربها."
echo " الناتج في output/ وملف .rbxlx يفتح في Ro-Studio."
echo "=================================================="
