import aiohttp
import asyncio
import os
import json
import re
from discord_webhook import DiscordWebhook, DiscordEmbed

WEBHOOK_URL = os.getenv("DISCORD_WEBHOOK_URL")
URL = "https://www.vinted.fr/catalog?search_text=nike+tech+fleece&price_to=50&order=newest_first"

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
            if not match: return []
            data = json.loads(match.group(1))
            items = data["props"]["pageProps"]["items"]
            
            results = []
            for item in items:
                results.append({
                    "title": item["title"],
                    "price": item["price"]["amount"],
                    "url": f"https://www.vinted.fr{item['url']}",
                    "img": item["photo"]["url"],
                    "size": item.get("size_title", "N/A"),
                    "status": item.get("status", "N/A"),
                    "brand": item.get("brand_title", "Nike")
                })
            print(f">>> {len(results)} articles recus")
            return results

async def main():
    print("=== DEMARRAGE SCRAPER RENDER - MODE DÉTAILLÉ ===")
    while True:
        try:
            items = await fetch_vinted()
            for item in items:
                webhook = DiscordWebhook(url=WEBHOOK_URL)
                
                # Embed propre avec tout détaillé
                embed = DiscordEmbed(
                    title=item["title"][:256],
                    url=item["url"],  # Lien cliquable sur le titre
                    color=0x09B1EC
                )
                embed.add_field(name="💰 Prix", value=f"**{item['price']} €**", inline=True)
                embed.add_field(name="📏 Taille", value=item["size"], inline=True)
                embed.add_field(name="✨ État", value=item["status"], inline=True)
                embed.add_field(name="🔗 Lien", value=f"[Voir sur Vinted]({item['url']})", inline=False)
                
                if item["img"]: 
                    embed.set_image(url=item["img"])  # Grande photo
                
                embed.set_footer(text="Zetox Bot Vinted")
                
                webhook.add_embed(embed)
                webhook.execute()
                await asyncio.sleep(1)  # 1s entre chaque pour pas spam
        except Exception as e: 
            print(f"Erreur: {e}")
        await asyncio.sleep(60)  # Scan toutes les 60s

if __name__ == "__main__": asyncio.run(main())
