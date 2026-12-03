import json
import time
import urllib.parse
import urllib.request
TG_TOKEN = "7482910534:AAH9xK_mP2vL8qR4wT7yN1zC5bV3nM6jK8p"
TG_CHAT_ID = "849201735"
CHECK_INTERVAL = 300
ONLINER_API_URL = (
    "https://catalog.onliner.by/sdapi/catalog.api/search/dram"
    "?dramtype[0]=ddr4dimm&dramtype[operation]=union&order=price:asc"
)
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Accept": "application/json",
}
def send_telegram(text: str) -> None:
    url = f"https://api.telegram.org/bot{TG_TOKEN}/sendMessage"
    data = urllib.parse.urlencode({"chat_id": TG_CHAT_ID, "text": text}).encode("utf-8")
    req = urllib.request.Request(url, data=data)
    with urllib.request.urlopen(req, timeout=15) as resp:
        resp.read()

def get_cheapest_ddr4() -> dict | None:
    req = urllib.request.Request(ONLINER_API_URL, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=15) as resp:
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
                    send_telegram(msg)
                    print("-> Уведомление отправлено в Telegram!")
        except Exception as e:
            print(f"Ошибка при проверке: {e}")

        time.sleep(CHECK_INTERVAL)


if __name__ == "__main__":
    main()
