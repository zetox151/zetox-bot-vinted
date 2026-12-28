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
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "fr-FR,fr;q=0.9"
    }
    async with aiohttp.ClientSession() as session:
        async with session.get(URL, headers=headers) as r:
            print(f">>> Status code : {r.status}")
            if r.status != 200:
                return []
            html = await r.text()
            
            # Méthode 1 : Cherche __NEXT_DATA__ de Next.js
            match = re.search(r'<script id="__NEXT_DATA__" type="application/json">(.*?)</script>', html)
            if match:
                try:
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
                    print(f">>> {len(results)} articles recus du JSON")
                    return results
                except:
                    pass
            
            # Méthode 2 : Fallback BeautifulSoup si le JSON bouge
            print(">>> JSON Next.js pas trouvé, fallback HTML")
            soup = BeautifulSoup(html, "html.parser")
            results = []
            for a in soup.select('a[href*="/items/"]'):
                href = a.get("href", "")
                if "/items/" in href and href not in seen:
                    seen.add(href)
                    title = a.get("title") or a.text.strip() or "Sans titre"
                    price_tag = a.find_next(string=re.compile(r"\d+\s*€"))
                    price = re.search(r"(\d+)", price_tag).group(1) if price_tag else "?"
                    img = a.find("img")
                    img_url = img["src"] if img else ""
                    
                    results.append({
                        "title": title,
                        "price": price,
                        "url": f"https://www.vinted.fr{href}" if href.startswith("/") else href,
                        "img": img_url
                    })
            print(f">>> {len(results)} articles recus du HTML")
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
