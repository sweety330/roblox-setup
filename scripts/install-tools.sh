#!/usr/bin/env bash
# تثبيت أدوات Luau وRojo على لينكس (Codespaces). اختياري — المولّد نفسه بيشتغل من غيرها.
set -u
mkdir -p "$HOME/.local/bin"
export PATH="$HOME/.local/bin:$PATH"

# Rojo — بناء مشروع Rojo لملف .rbxl
if ! command -v rojo >/dev/null 2>&1; then
  echo "Installing Rojo..."
  tmp="$(mktemp -d)"
  if curl -fsSL -o "$tmp/rojo.zip" \
      "https://github.com/rojo-rbx/rojo/releases/download/v7.4.4/rojo-7.4.4-linux-x86_64.zip"; then
    (cd "$tmp" && unzip -o -q rojo.zip && install -m 755 rojo "$HOME/.local/bin/rojo") \
      || echo "Rojo install failed — المولّد لسه شغال من غيره"
  else
    echo "Rojo download failed — المولّد لسه شغال من غيره"
  fi
  rm -rf "$tmp"
fi

# Luau — فحص وتشغيل سكربتات Luau
if ! command -v luau >/dev/null 2>&1; then
  echo "Installing Luau..."
  tmp="$(mktemp -d)"
  if curl -fsSL -o "$tmp/luau.zip" \
      "https://github.com/luau-lang/luau/releases/download/0.635/luau-ubuntu.zip"; then
    (cd "$tmp" && unzip -o -q luau.zip && install -m 755 luau luau-compile "$HOME/.local/bin/" 2>/dev/null) \
      || echo "Luau install failed"
  else
    echo "Luau download failed"
  fi
  rm -rf "$tmp"
fi

command -v rojo >/dev/null && rojo --version || echo "rojo: not installed"
command -v luau >/dev/null && luau --version || echo "luau: not installed"
echo "Done. جرّب: python3 generate_map.py --template island --name MyIsland"
