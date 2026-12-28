import aiohttp
import asyncio
import os
from discord_webhook import DiscordWebhook, DiscordEmbed

WEBHOOK_URL = os.environ["DISCORD_WEBHOOK_URL"]
VINTED_URL = "https://www.vinted.fr/api/v2/catalog/items?search_text=nike+tech+fleece&price_to=50&order=newest_first"

async def get_items():
    async with aiohttp.ClientSession() as session:
        headers = {"User-Agent": "Mozilla/5.0"}
        async with session.get(VINTED_URL, headers=headers) as r:
            data = await r.json()
            return data.get("items", [])

def send_discord(item):
    webhook = DiscordWebhook(url=WEBHOOK_URL)
    
    prix = float(item["price"]["amount"])
    prix_total = round(prix * 1.07, 2)
    url_article = f"https://www.vinted.fr{item['path']}"
    
    # TITRE : "37,45 € · Ensemble Nike Running Division"
    embed = DiscordEmbed(
        title=f"{prix} € · {item['title']}",
        url=url_article,
    )    )
    
    # GRANDE IMAGE
    embed.set_image(url=item["photo"]["url"])
    
    # 4 BOUTONS comme sur l'image
    embed.add_embed_field(name="", value=f"[Voir sur Vinted]({url_article})", inline=True)
    embed.add_embed_field(name="", value=f"[🛒 Commander avant]({url_article})", inline=True)
    embed.add_embed_field(name="", value=f"[Contacter]({url_article})", inline=True)
    embed.add_embed_field(name="", value=f"[Tableau de bord]({url_article})", inline=True)
    
    # FOOTER : prix total + taille + état + marque
    taille = item.get("size_title", "N/A")
    etat = item.get("status", "N/A")
    marque = item.get("brand_title", "Nike")
    embed.set_footer(text=f"{prix_total} € + protection acheteurs · {taille} · {etat} · {marque}")
    
    webhook.add_embed(embed)
    webhook.execute()

async def main():
    items = await get_items()
    for item in items[:5]:
        send_discord(item)
        await asyncio.sleep(1)

if __name__ == "__main__":
    asyncio.run(main())
        color="5865F2"
    )
    
    # GRANDE IMAGE
    embed.set_image(url=item["photo"]["url"])
    
    # 4 BOUTONS comme sur ton image
    embed.add_embed_field(name="", value=f"[Voir sur Vinted]({url_article})", inline=True)
    embed.add_embed_field(name="", value=f"[🛒 Commander avant]({url_article})", inline=True)
    embed.add_embed_field(name="", value=f"[Contacter]({url_article})", inline=True)
    embed.add_embed_field(name="", value=f"[Tableau de bord]({url_article})", inline=True)
    
    # FOOTER : "35,00 € + protection acheteurs · M · Neuf sans étiquette · Nike"
    taille = item.get("size_title", "N/A")
    etat = item.get("status", "N/A")
    marque = item.get("brand_title", "Nike")
    embed.set_footer(text=f"{prix_total} € + protection acheteurs · {taille} · {etat} · {marque}")
    
    webhook.add_embed(embed)
    webhook.execute()

async def main():
    items = await get_items()
    for item in items[:5]:
        send_discord(item)
        await asyncio.sleep(1)

if __name__ == "__main__":
    asyncio.run(main())
