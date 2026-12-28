import aiohttp
import asyncio
import os
import json
import re
from discord_webhook import DiscordWebhook, DiscordEmbed

WEBHOOK_URL = os.getenv("DISCORD_WEBHOOK_URL")
URL = "https://www.vinted.fr/catalog?search_text=nike+tech+fleece&price_to=50&order=newest_first"
seen = set()

async def fetch_vinted():
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept-Language": "fr-FR,fr;q=0.9"
    }
    async with aiohttp.ClientSession() as session:
        async with session.get(URL, headers=headers) as r:
            print(f">>> Status code : {r.status}")
            if r.status != 200: return []
            html = await r.text()
            match = re.search(r'<script id="__NEXT_DATA__" type="application/json">(.*?)</script>', html)
            if not match: 
                print(">>> Pas de JSON trouvé")
                return []
            data = json.loads(match.group(1))
            items = data["props"]["pageProps"]["items"]
            results = []
            for item in items:
                item_id = str(item["id"])
                if item_id not in seen:
                    seen.add(item_id)
                    results.append({
                        "title": item["title"],
                        "price": item["price"]["amount"],
                        "url": f"https://www.vinted.fr{item['url']}",
                        "img": item["photo"]["url"]
                    })
            print(f">>> {len(results)} articles recus")
            return results

async def main():
    print("=== DEMARRAGE SCRAPER RENDER ===")
    while True:
        try:
            items = await fetch_vinted()
            for item in items:
                webhook = DiscordWebhook(url=WEBHOOK_URL)
                embed = DiscordEmbed(title=item["title"][:256], url=item["url"], color=0x09B1EC)
                embed.add_field(name="Prix", value=f"{item['price']} €", inline=True)
                if item["img"]: embed.set_thumbnail(url=item["img"])
                webhook.add_embed(embed)
                webhook.execute()
                await asyncio.sleep(1)
        except Exception as e: print(f"Erreur: {e}")
        await asyncio.sleep(60)

if __name__ == "__main__": asyncio.run(main())
