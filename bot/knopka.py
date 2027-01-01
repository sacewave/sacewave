# Бот на 10 минут: отвечает на "@бот" в любом чате маленьким сообщением с кнопкой.
import json, os, sys, time, urllib.request, urllib.error

TEXT = "для тебя 🤍"
BUTTON = "открыть"
APP = "love"          # короткие имена из /newapp
APP2 = "kisya"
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



def card(ident, title, url):
    return {"type": "article", "id": ident, "title": title, "description": "нажми, чтобы отправить",
            "input_message_content": {"message_text": TEXT},
            "reply_markup": {"inline_keyboard": [[{"text": BUTTON, "url": url}]]}}


base = f"https://t.me/{me['username']}"
cards = [card("elka", "Ёлка", f"{base}/{APP}")]
KEY = os.environ.get("KISYA_KEY", "").strip()
if KEY:  # ключ расшифровки уезжает только внутри кнопки
    cards.insert(0, card("prosti", "Прости меня", f"{base}/{APP2}?startapp={KEY}"))
else:
    print("Секрет KISYA_KEY не добавлен, показываю только ёлку", flush=True)
owner = None  # отвечаем только тому, кто написал первым после включения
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
            who = u["inline_query"]["from"]["id"]
            owner = owner or who
            if who != owner:
                continue
            try:
                call("answerInlineQuery", inline_query_id=u["inline_query"]["id"], results=cards, cache_time=5, is_personal=True)
                print("Показал кнопку", flush=True)
            except RuntimeError as e:
                print(e, flush=True)
print("10 минут прошли, бот выключился")
