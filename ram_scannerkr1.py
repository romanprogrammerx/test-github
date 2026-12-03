import json
import os
import time
import urllib.parse
import urllib.request

TG_TOKEN = os.getenv("TG_TOKEN", "9238440103:AAE5WeZz-pX5NO_K_ys6JP9--8RkHrcPgRU")
TG_CHAT_ID = os.getenv("TG_CHAT_ID", "")
CHECK_INTERVAL = 300

ONLINER_API_URL = (
    "https://catalog.onliner.by/sdapi/catalog.api/search/dram"
    "?dramtype[0]=ddr4dimm&dramtype[operation]=union&order=price:asc"
)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Referer": "https://catalog.onliner.by/dram",
}


def detect_chat_id() -> str:
    url = f"https://api.telegram.org/bot{TG_TOKEN}/getUpdates"
    with urllib.request.urlopen(url, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    updates = data.get("result", [])
    if not updates:
        raise RuntimeError("Бот не видит сообщений! Открой своего бота в Telegram и напиши ему 'привет'.")

    chat_id = str(updates[-1]["message"]["chat"]["id"])
    print(f"Найден твой TG_CHAT_ID: {chat_id}")
    return chat_id


def send_telegram(chat_id: str, text: str) -> None:
    url = f"https://api.telegram.org/bot{TG_TOKEN}/sendMessage"
    data = urllib.parse.urlencode({"chat_id": chat_id, "text": text}).encode("utf-8")
    req = urllib.request.Request(url, data=data)
    with urllib.request.urlopen(req, timeout=20) as resp:
        resp.read()


def get_cheapest_ddr4() -> dict | None:
    req = urllib.request.Request(ONLINER_API_URL, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    for item in data.get("products", []):
        prices = item.get("prices")
        if prices and prices.get("price_min"):
            return {
                "name": item["full_name"],
                "price": float(prices["price_min"]["amount"]),
                "currency": prices["price_min"]["currency"],
                "url": item["html_url"],
            }
    return None


def main() -> None:
    chat_id = TG_CHAT_ID
    lowest_price = None
    print("Запуск мониторинга самой дешевой DDR4 на Onliner...")

    while True:
        try:
            cheapest = get_cheapest_ddr4()
            if cheapest:
                price = cheapest["price"]
                print(f"Текущий минимум: {price} {cheapest['currency']} — {cheapest['name']}")

                if lowest_price is None or price < lowest_price:
                    lowest_price = price
                    msg = (
                        f"🔥 Новая минимальная цена на DDR4!\n\n"
                        f"📦 {cheapest['name']}\n"
                        f"💰 Цена: {price} {cheapest['currency']}\n"
                        f"🔗 {cheapest['url']}"
                    )
                    if not chat_id:
                        chat_id = detect_chat_id()
                    send_telegram(chat_id, msg)
                    print("-> Уведомление отправлено в Telegram!")
        except Exception as e:
            print(f"Ошибка: {e}")

        time.sleep(CHECK_INTERVAL)


if __name__ == "__main__":
    main()