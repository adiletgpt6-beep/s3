#!/usr/bin/env bash
# Публикует ролик в Instagram @sakinah.day и готовит уведомление: обложка, описание, ссылка.
#   bash reklama/post/post.sh s2 «Лимон конверт» ПАПКА          опубликовать (если ещё не вышел)
#   bash reklama/post/post.sh s2 «Лимон конверт» ПАПКА report   только уведомление, ничего не публикует
# В ПАПКЕ появятся NAME-oblozhka.jpg и NAME-opisanie.txt (то, что реально стоит в посте).
# После этого ОБЯЗАТЕЛЬНО отправить оба файла и ссылку пользователю уведомлением (SendUserFile, status=proactive).
set -euo pipefail
name=$1 title=$2 out=$3 mode=${4:-publish}
B=https://raw.githubusercontent.com/adiletgpt6-beep/s3/claude/trusting-clarke-jowdjl/reklama/post
L="https://graph.facebook.com/v23.0/17841474308201271/media?fields=timestamp,permalink,caption,thumbnail_url&limit=25"
mkdir -p "$out"
curl -sfL "$B/$name-ky.txt" -o "$out/.$name.txt"
curl -sfL "$B/$name-ky.jpg" -o "$out/$name-oblozhka.jpg"
grep -qF "$title" "$out/.$name.txt" || { echo "Название «$title» не из описания $name" >&2; exit 1; }
# 0 — пост найден, 3 — такого поста нет, остальное — ответ Инстаграма не получен: тогда не публикуем.
find_post() {
  curl -sf -H "Authorization: Bearer proxy-injected" "$L" -o "$out/.media.json" || return 1
  python3 - "$title" "$out" "$name" <<'P'
import json, sys, urllib.request
title, out, name = sys.argv[1:]
post = next((m for m in json.load(open(out + "/.media.json"))["data"] if title in m.get("caption", "")), None)
if not post:
    sys.exit(3)
text = post["caption"]
open(f"{out}/{name}-opisanie.txt", "w").write(text + "\n")
print("ССЫЛКА", post["permalink"])
print("ВРЕМЯ", post["timestamp"])
print("ОПИСАНИЕ", "совпадает" if text.strip() == open(f"{out}/.{name}.txt").read().strip() else "ОТЛИЧАЕТСЯ")
try:
    urllib.request.urlretrieve(post["thumbnail_url"], f"{out}/.{name}-live.jpg")
    print("ОБЛОЖКА В ПОСТЕ", f"{out}/.{name}-live.jpg")
except Exception as error:
    print("обложку из поста скачать не удалось:", error)
P
}
rc=0; find_post || rc=$?
if [ "$rc" = 3 ] && [ "$mode" = publish ]; then
  bash ~/.claude/skills/sakinah-instagram/ig-publish.sh reel "$B/$name-ky.mp4" "$out/.$name.txt" "$B/$name-ky.jpg"
  sleep 4; rc=0; find_post || rc=$?
elif [ "$rc" = 0 ]; then echo "Пост уже есть, второй раз не публикую"; fi
[ "$rc" = 0 ] || { echo "Пост не найден или Инстаграм не ответил (код $rc)" >&2; exit "$rc"; }
echo "ОТПРАВИТЬ ПОЛЬЗОВАТЕЛЮ: $out/$name-oblozhka.jpg $out/$name-opisanie.txt"
