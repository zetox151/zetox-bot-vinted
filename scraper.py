import asyncio
import aiohttp
from discord_webhook import DiscordWebhook, DiscordEmbed
import os

WEBHOOK_URL = os.getenv('DISCORD_WEBHOOK_URL')
PROXY = "http://skdehnqz:g9aquz17c7sn@198.46.161.42:6544"

# Tu peux mettre des seuils différents par recherche
RECHERCHES = {
    "nike+trail": 40,           # bonne affaire si < 40€
    "nike+running": 35,
    "nike+veste+bresil": 45,
    "nike+veste+running": 40,
    "under+armour+bas": 25,
    "under+armour+ensemble": 35,
    "nike+tech+fleece": 50,
    "nike+araignee": 60,
    "nike+jordan": 70
}

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'application/json'
}

async def get_items(search):
    url = f"https://www.vinted.fr/api/v2/catalog/items?search_text={search}&price_to=80&order=newest_first&per_page=10"
    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(url, headers=HEADERS, proxy=PROXY, timeout=10) as r:
                if r.status == 200:
                    data = await r.json()
                    return data.get('items', [])
                return []
        except:
            return []

def send_discord(item, recherche, seuil_bonne_affaire):
    webhook = DiscordWebhook(url=WEBHOOK_URL)
    
    prix = float(item['price']['amount'])
    est_bonne_affaire = prix <= seuil_bonne_affaire
    
    # Si bonne affaire = titre rouge + emoji feu
    if est_bonne_affaire:
        titre = f"🔥 BONNE AFFAIRE 🔥 {item['title'][:200]}"
        couleur = 'ff0000'  # rouge
    else:
        titre = item['title'][:256]
        couleur = '03b2f8'  # bleu
    
    embed = DiscordEmbed(title=titre, color=couleur)
    
    if item['photos']:
        embed.set_image(url=item['photos'][0]['url'])
    
    embed.add_embed_field(name='Prix', value=f"**{item['price']['amount']}€**", inline=True)
    embed.add_embed_field(name='Taille', value=item.get('size_title', 'N/A'), inline=True)
    embed.add_embed_field(name='Recherche', value=recherche.replace('+', ' '), inline=True)
    
    if est_bonne_affaire:
        embed.add_embed_field(name='⚠️ DEAL', value=f"Sous les {seuil_bonne_affaire}€", inline=False)
    
    embed.set_url(f"https://www.vinted.fr{item['path']}")
    embed.set_footer(text='Zetox Bot Vinted')
    
    webhook.add_embed(embed)
    webhook.execute()

async def main():
    total_trouve = 0
    webhook = DiscordWebhook(url=WEBHOOK_URL)
    
    for recherche, seuil in RECHERCHES.items():
        items = await get_items(recherche)
        
        for item in items[:3]:
            send_discord(item, recherche, seuil)
            total_trouve += 1
            await asyncio.sleep(1.5)
        
        await asyncio.sleep(2)
    
    if total_trouve == 0:
        embed = DiscordEmbed(title="Bot Vinted : Actif", description="0 nouveau résultat", color='ff0000')
        webhook.add_embed(embed)
        webhook.execute()

if __name__ == "__main__":
    asyncio.run(main())
