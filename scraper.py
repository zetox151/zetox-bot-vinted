import asyncio
import aiohttp
from discord_webhook import DiscordWebhook, DiscordEmbed
import os

WEBHOOK_URL = os.getenv('DISCORD_WEBHOOK_URL')

RECHERCHES = {
    "【entity-nike¦canonical_name=nike】+trail": 40,
    "【entity-nike¦canonical_name=nike】+running": 35,
    "【entity-nike¦canonical_name=nike】+veste+bresil": 45,
    "【entity-nike¦canonical_name=nike】+veste+running": 40,
    "under+armour+bas": 25,
    "under+armour+ensemble": 35,
    "【entity-nike¦canonical_name=nike】+tech+fleece": 50,
    "【entity-nike¦canonical_name=nike】+araignee": 60,
}

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'application/json'
}

async def get_items(search):
    url = f"https://www.vinted.fr/api/v2/catalog/items?search_text={search}&price_to=80&order=newest_first&per_page=10"
    async with aiohttp.ClientSession() as session:
        try:
            await session.get("https://www.vinted.fr/", headers=HEADERS, timeout=10)
            async with session.get(url, headers=HEADERS, timeout=10) as r:
                if r.status == 200:
                    data = await r.json()
                    return data.get('items', [])
                return []
        except:
            return []

def send_discord(item, recherche, seuil):
    webhook = DiscordWebhook(url=WEBHOOK_URL)
    prix = float(item['price']['amount'])
    total = item.get('total_item_price', {}).get('amount', prix)

    if prix <= seuil:
        titre = f"🔥 BONNE AFFAIRE 🔥 {item['title'][:200]}"
        couleur = 'ff0000'
    else:
        titre = item['title'][:256]
        couleur = '03b2f8'

    embed = DiscordEmbed(title=titre, color=couleur, description=item.get('description', '')[:500])

    if item.get('photos'):
        embed.set_image(url=item['photos'][0]['url'])

    embed.add_embed_field(name='Prix', value=f"{prix}€", inline=True)
    embed.add_embed_field(name='Prix total', value=f"{total}€", inline=True)
    embed.add_embed_field(name='Taille', value=item.get('size_title', 'N/A'), inline=True)
    embed.add_embed_field(name='État', value=item.get('status', 'N/A'), inline=True)
    embed.add_embed_field(name='Recherche', value=recherche.replace('+', ' '), inline=True)
    embed.set_url(f"https://www.vinted.fr{item['path']}")
    embed.set_footer(text='Zetox Bot Vinted')

    webhook.add_embed(embed)
    webhook.execute()

async def main():
    total = 0
    for recherche, seuil in RECHERCHES.items():
        items = await get_items(recherche)
        for item in items[:3]:
            send_discord(item, recherche, seuil)
            total += 1
            await asyncio.sleep(1)
        await asyncio.sleep(2)

    if total == 0:
        webhook = DiscordWebhook(url=WEBHOOK_URL)
        embed = DiscordEmbed(title="Bot Vinted : Actif", description="0 article trouvé", color='ff0000')
        webhook.add_embed(embed)
        webhook.execute()

if __name__ == "__main__":
    asyncio.run(main())
