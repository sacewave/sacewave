# Бот на 10 минут: отвечает на "@бот" в любом чате маленьким сообщением с кнопкой.
import json, os, sys, time, urllib.request, urllib.error

TEXT = "для тебя 🤍"
BUTTON = "открыть"
APP = "love"          # короткое имя из /newapp
MINUTES = float(os.environ.get("MINUTES", "10"))

TOKEN = os.environ.get("BOT_TOKEN", "").strip()
API = os.environ.get("API_BASE", "https://api.telegram.org")
if not TOKEN:
    sys.exit("Нет секрета BOT_TOKEN: Settings → Secrets and variables → Actions")


def call(method, **data):
    req = urllib.request.Request(f"{API}/bot{TOKEN}/{method}", json.dumps(data).encode(),
                                 {"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            return json.load(r)["result"]
    except urllib.error.HTTPError as e:
        # адрес с токеном в лог не печатаем
        try:
            why = json.load(e).get("description", "")
        except ValueError:
            why = ""
        raise RuntimeError(f"{method}: {e.code} {why}") from None


try:
    me = call("getMe")
except RuntimeError as e:
    sys.exit(f"Токен не подошёл. {e}")
print("Бот включён: @" + me["username"], flush=True)
if not me.get("supports_inline_queries"):
    sys.exit("Инлайн-режим выключен: отправь @BotFather команду /setinline и запусти снова")

card = [{
    "type": "article", "id": "elka", "title": TEXT, "description": "нажми, чтобы отправить",
    "input_message_content": {"message_text": TEXT},
    "reply_markup": {"inline_keyboard": [[{"text": BUTTON, "url": f"https://t.me/{me['username']}/{APP}"}]]},
}]
end, offset = time.time() + MINUTES * 60, 0
while time.time() < end:
    try:
        updates = call("getUpdates", offset=offset, timeout=20)
    except RuntimeError as e:
        if " 409 " in str(e) or " 401 " in str(e):
            sys.exit(f"Бот уже занят другой программой. {e}")
        print(e, flush=True); time.sleep(3); continue
    except OSError:
        time.sleep(3); continue
    for u in updates:
        offset = u["update_id"] + 1
        if "inline_query" in u:
            try:
                call("answerInlineQuery", inline_query_id=u["inline_query"]["id"], results=card, cache_time=3600)
                print("Показал кнопку", flush=True)
            except RuntimeError as e:
                print(e, flush=True)
print("10 минут прошли, бот выключился")
