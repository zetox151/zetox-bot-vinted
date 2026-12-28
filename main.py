import discord
import asyncio
import os
import aiohttp
from bs4 import BeautifulSoup

TOKEN = os.getenv("DISCORD_TOKEN")
CHANNEL_ID = int(os.getenv("CHANNEL_ID"))

URL = "https://www.vinted.fr/catalog?search_text=nike+tech&price_to=50&order=newest_first"

intents = discord.Intents.default()
bot = discord.Client(intents=intents)

@bot.event
async def on_ready():
    print("Bot Vinted connecte !")
    bot.loop.create_task(check_vinted())

async def check_vinted():
    await bot.wait_until_ready()
    channel = bot.get_channel(CHANNEL_ID)
    seen = set()
    
    while True:
        try:
            headers = {"User-Agent": "Mozilla/5.0"}
            async with aiohttp.ClientSession() as session:
                async with session.get(URL, headers=headers) as r:
                    print(f">>> Status code : {r.status}")
                    html = await r.text()
                    
            soup = BeautifulSoup(html, 'html.parser')
            items = soup.select('div[class*="feed-grid__item"]')
            print(f">>> {len(items)} articles recus du HTML")
            
            for item in items[:5]:
                link_tag = item.select_one('a')
                if not link_tag: continue
                link = "https://www.vinted.fr" + link_tag['href']
                if link in seen: continue
                seen.add(link)
                
                title = item.select_one('div[class*="ItemBox_title"]').text.strip() if item.select_one('div[class*="ItemBox_title"]') else "Sans titre"
                price = item.select_one('div[class*="ItemBox_price"]').text.strip() if item.select_one('div[class*="ItemBox_price"]') else "?"
                img = item.select_one('img')
                img_url = img['src'] if img else None
                
                embed = discord.Embed(title=title, url=link, description=f"**Prix : {price}**")
                if img_url: embed.set_image(url=img_url)
                await channel.send(embed=embed)
                await asyncio.sleep(1)
                
        except Exception as e:
            print(f"Erreur: {e}")
            
        await asyncio.sleep(60)

bot.run(TOKEN)
