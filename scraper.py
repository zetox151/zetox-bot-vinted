import asyncio
import aiohttp
from discord_webhook import DiscordWebhook, DiscordEmbed
import os

WEBHOOK_URL = os.getenv('DISCORD_WEBHOOK_URL')
PROXY = "http://skdehnqz:g9aquz17c7sn@198.46.161.42:6544"
VINTED_URL = "https://www.vinted.fr/api/v2/catalog/items?search_text=nike+tech+fleece&price_to=50&order=newest_first&per_page=20"

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'application/json'
}

async def get_items():
    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(VINTED_URL, headers=HEADERS, proxy=PROXY, timeout=10) as r:
                if r.status == 200:
                    data = await r.json()
                    return data.get('items', [])
                else:
                    print(f"Erreur Vinted: {r.status}")
                    return []
        except Exception as e:
            print(f"Erreur proxy: {e}")
            return []

def send_discord(item):
    webhook = DiscordWebhook(url=WEBHOOK_URL)
    embed = DiscordEmbed(title=item['title'][:256], color='03b2f8')
    embed.set_image(url=item['photos'][0]['url'])
    embed.add_embed_field(name='Prix', value=f"{item['price']['amount']}€")
    embed.add_embed_field(name='Taille', value=item['size_title'])
    embed.add_embed_field(name='État', value=item['status'])
    embed.set_url(f"https://www.vinted.fr{item['path']}")
    webhook.add_embed(embed)
    webhook.execute()

async def main():
    items = await get_items()
    webhook = DiscordWebhook(url=WEBHOOK_URL)
    
    if not items:
        print("Aucun item ou proxy bloqué")
        embed = DiscordEmbed(title="Bot Vinted : Actif", description="Il tourne mais Vinted n'a renvoyé aucun article", color='ff0000')
        webhook.add_embed(embed)
        webhook.execute()
        return
    
    for item in items[:5]:
        send_discord(item)
        await asyncio.sleep(1)

if __name__ == "__main__":
    asyncio.run(main())
