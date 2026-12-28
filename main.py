import discord
import aiohttp
import asyncio
import os
from bs4 import BeautifulSoup
import json
import re

TOKEN = os.getenv("DISCORD_TOKEN")
CHANNEL_ID = int(os.getenv("CHANNEL_ID"))
URL = "https://www.vinted.fr/catalog?search_text=nike+tech+fleece&price_to=50&order=newest_first"

intents = discord.Intents.default()
client = discord.Client(intents=intents)
seen = set()

async def fetch_vinted():
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml"
    }
    async with aiohttp.ClientSession() as session:
        async with session.get(URL, headers=headers) as r:
            print(f">>> Status code : {r.status}")
            if r.status != 200:
                return []
            html = await r.text()
            
            # Nouvelle méthode : cherche le JSON dans la page
            match = re.search(r'<script type="application/json" data-js-react-on-rails-store="MainStore">({.*?})</script>', html)
            if not match:
                print(">>> Pas de JSON trouvé")
                return []
                
            data = json.loads(match.group(1))
            items = data.get("items", {}).get("catalogItems", {}).get("byId", {})
            
            results = []
            for item_id, item in items.items():
                if item_id not in seen:
                    seen.add(item_id)
                    results.append({
                        "title": item.get("title", "Sans titre"),
                        "price": item.get("price", {}).get("amount", "?"),
                        "url": f"https://www.vinted.fr{item.get('path')}",
                        "img": item.get("photo", {}).get("url", "")
                    })
            print(f">>> {len(results)} articles recus")
            return results

@client.event
async def on_ready():
    print("=== DEMARRAGE BOT ===")
    print(f"Bot Vinted connecte !")
    channel = client.get_channel(CHANNEL_ID)
    
    while True:
        try:
            items = await fetch_vinted()
            for item in items:
                embed = discord.Embed(
                    title=item["title"][:256],
                    url=item["url"],
                    color=0x09B1EC
                )
                embed.add_field(name="Prix", value=f"{item['price']} €", inline=True)
                if item["img"]:
                    embed.set_image(url=item["img"])
                await channel.send(embed=embed)
                await asyncio.sleep(1)
        except Exception as e:
            print(f"Erreur: {e}")
        await asyncio.sleep(60)

client.run(TOKEN)
