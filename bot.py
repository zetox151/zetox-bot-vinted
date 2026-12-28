import 【entity-discord¦canonical_name=discord】
import asyncio
import os
from imap_tools import MailBox, AND

TOKEN = os.getenv("DISCORD_TOKEN")
CHANNEL_ID = int(os.getenv("CHANNEL_ID"))
EMAIL = os.getenv("GMAIL_EMAIL")
APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD")

intents = 【entity-discord¦canonical_name=discord】.Intents.default()
bot = 【entity-discord¦canonical_name=discord】.Client(intents=intents)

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
                        
                        sujet = msg.subject
                        lien = "Ouvre le mail Vinted"
                        for line in msg.text.split('\n'):
                            if 'vinted.fr/items/' in line:
                                lien = line.strip()
                                break
                        
                        embed = discord.Embed(
                            title="🔥 Nouvelle offre Vinted",
                            description=sujet,
                            color=0x09B1BA
                        )
                        embed.add_field(name="Voir l'article", value=lien, inline=False)
                        embed.set_footer(text="Zetox Bot Vinted")
                        await channel.send(embed=embed)
                        
                        mailbox.flag(msg.uid, ['\\Seen'], True)
        except Exception as e:
            print(f"Erreur : {e}")
            
        await asyncio.sleep(300)

@bot.event
async def on_ready():
    print(f"{bot.user} est connecté !")
    bot.loop.create_task(check_mails_vinted())

bot.run(TOKEN)