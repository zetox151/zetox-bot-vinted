import aiohttp
import asyncio
import os
import json
from discord_webhook import DiscordWebhook, DiscordEmbed

WEBHOOK_URL = os.environ["DISCORD_WEBHOOK_URL"]
VINTED_URL = "https://www.vinted.fr/api/v2/catalog/items?search_text=nike+tech+fleece&price_to=50&order=newest_first&per_page=20"
VINTED_BASE = "https://www.vinted.fr"

# PROXY WEBSHARE - prends le 1er de ta liste
PROXY = "http://skdehnqz:g9aquz17c7sn@45.38.107.97:6014"

async def get_items():
    async with aiohttp.ClientSession() as session:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "application/json, text/plain, */*",
            "Accept-Language": "fr-FR,fr;q=0.9",
            "Referer": "https://www.vinted.fr/",
            "X-Requested-With": "XMLHttpRequest"
        }
        
        # 1. On récupère les cookies via le proxy
        async with session.get(VINTED_BASE, headers=headers, proxy=PROXY) as r:
            await r.text()
        
        # 2. On tape l'API via le proxy
        async with session.get(VINTED_URL, headers=headers, proxy=PROXY) as r:
            text = await r.text()
            try:
                data = json.loads(text)
                return data.get("items", [])
            except:
                print("Erreur Vinted - Réponse:")
                print(text[:300])
                return []

def send_discord(item):
    webhook = DiscordWebhook(url=WEBHOOK_URL)
    prix = float(item["price"]["amount"])
    prix_total = round(prix * 1.07, 2)
    url_article = f"https://www.vinted.fr{item['path']}"
    
    embed = DiscordEmbed(
        title=f"{prix} € · {item['title']}",
        url=url_article,
        color="5865F2"
    )
    embed.set_image(url=item["photo"]["url"])
    embed.add_embed_field(name="", value=f"[Voir sur Vinted]({url_article})", inline=True)
    embed.add_embed_field(name="", value=f"[🛒 Commander avant]({url_article})", inline=True)
    
    taille = item.get("size_title", "N/A")
    embed.set_footer(text=f"{prix_total} € + protection · {taille}")
    
    webhook.add_embed(embed)
    webhook.execute()

async def main():
    items = await get_items()
    if not items:
        print("Aucun item ou proxy bloqué")
        return
    for item in items[:5]:
        send_discord(item)
        await asyncio.sleep(1)

if __name__ == "__main__":
    asyncio.run(main())
