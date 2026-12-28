import discord
import asyncio
import os
import re
from imap_tools import MailBox, AND
from bs4 import BeautifulSoup

TOKEN = os.getenv("DISCORD_TOKEN")
CHANNEL_ID = int(os.getenv("CHANNEL_ID"))
EMAIL = os.getenv("GMAIL_EMAIL")
APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD")

# ==== FILTRES ====
PRIX_MAX = 50  # Change ici ton prix max, mets 999 si tu veux tout
MOTS_CLES_BAN = ["défaut", "tâche", "trou"]  # Laisse vide [] si tu veux tout
# =================

intents = discord.Intents.default()
bot = discord.Client(intents=intents)

def extraire_infos(msg):
    html = msg.html
    
    # 1. Lien Vinted
    lien = "Lien introuvable"
    for line in msg.text.split('\n'):
        if 'vinted.fr/items/' in line:
            lien = line.strip().replace('<', '').replace('>', '')
            break
    
    # 2. Prix
    prix = "??€"
    prix_match = re.findall(r'(\d+[,.]?\d*)\s*€', msg.subject + msg.text)
    if prix_match:
        prix = f"{prix_match[0]}€"
    
    # 3. Photo de l'article
    image_url = None
    if html:
        soup = BeautifulSoup(html, 'html.parser')
        imgs = soup.find_all('img')
        for img in imgs:
            src = img.get('src', '')
            # Vinted utilise images1.vinted.net pour les articles
            if 'images1.vinted.net' in src or 'images.vinted.net' in src:
                image_url = src
                break
    
    return lien, prix, image_url

def est_bonne_affaire(prix, sujet):
    # Check prix max
    prix_num = re.findall(r'(\d+)', prix)
    if prix_num and int(prix_num[0]) > PRIX_MAX:
        return False
    
    # Check mots bannis
    texte = sujet.lower()
    for mot in MOTS_CLES_BAN:
        if mot in texte:
            return False
    
    return True

async def check_mails_vinted():
    await bot.wait_until_ready()
    channel = bot.get_channel(CHANNEL_ID)
    deja_vus = set()
    
    while not bot.is_closed():
        try:
            with MailBox('imap.gmail.com').login(EMAIL, APP_PASSWORD, 'INBOX') as mailbox:
                for msg in mailbox.fetch(AND(seen=False, from_='noreply@vinted.fr')):
                    if msg.uid not in deja_vus:
                        deja_vus.add(msg.uid)
                        
                        lien, prix, image_url = extraire_infos(msg)
                        
                        # Filtre
                        if not est_bonne_affaire(prix, msg.subject):
                            print(f"Skip: {prix} | {msg.subject}")
                            mailbox.flag(msg.uid, ['\\Seen'], True)
                            continue
                        
                        # On poste que si on a le lien
                        if 'vinted.fr/items/' not in lien:
                            continue
                        
                        embed = discord.Embed(
                            title=f"💰 {prix}",
                            url=lien,
                            color=0x09B1BA
                        )
                        if image_url:
                            embed.set_image(url=image_url)
                        embed.set_footer(text="Clique sur le prix pour voir l'annonce")
                        
                        await channel.send(embed=embed)
                        mailbox.flag(msg.uid, ['\\Seen'], True)
                        
        except Exception as e:
            print(f"Erreur : {e}")
            
        await asyncio.sleep(180)  # Check toutes les 3min

@bot.event
async def on_ready():
    print(f"{bot.user} est connecté ! Envoie que sous {PRIX_MAX}€")
    bot.loop.create_task(check_mails_vinted())

bot.run(TOKEN)
