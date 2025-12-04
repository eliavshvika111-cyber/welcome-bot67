import discord
from discord.ext import commands
import os
from datetime import datetime

intents = discord.Intents.default()
intents.members = True
intents.invites = True

bot = commands.Bot(command_prefix="!", intents=intents)

# שמירת הזמנות קיימות
invites_cache = {}

@bot.event
async def on_ready():
    print(f"Bot is online as {bot.user}")
    for guild in bot.guilds:
        invites_cache[guild.id] = await guild.invites()
    print("Invite cache loaded.")


def find_used_invite(before, after):
    for old in before:
        for new in after:
            if old.code == new.code and old.uses < new.uses:
                return new
    return None


@bot.event
async def on_member_join(member):
    guild = member.guild

    # ערוץ ברוכים הבאים — שנה למזהה שלך אם צריך
    channel = guild.system_channel
    if channel is None:
        print("No system channel found!")
        return

    before = invites_cache.get(guild.id, [])
    after = await guild.invites()

    used = find_used_invite(before, after)

    invites_cache[guild.id] = after  # עדכון кеш

    # פרטי הזמנה
    invite_code = used.code if used else "לא ידוע"
    inviter = used.inviter.mention if used else "לא ידוע"
    uses = used.uses if used else "0"

    # תמונת פרופיל
    avatar = member.avatar.url if member.avatar else member.default_avatar.url

    # Embed
    embed = discord.Embed(
        title="ברוך הבא לשרת! 👋",
        description=f"הצטרף אלינו עכשיו! 😊\n{member.mention}",
        color=discord.Color.blue(),
        timestamp=datetime.utcnow()
    )

    embed.set_thumbnail(url=avatar)
    embed.add_field(
        name="⏰ נכנסת בתאריך",
        value=datetime.utcnow().strftime("%A, %B %d, %Y at %I:%M %p"),
        inline=False
    )
    embed.add_field(
        name="✉️ פרטי ההזמנה",
        value=f"על ידי: {inviter}\n"
              f"קוד הזמנה: **{invite_code}**\n"
              f"שימושים כעת: **{uses}**",
        inline=False
    )
    embed.set_footer(text=f"{guild.name} | {datetime.utcnow().date()}")

    await channel.send(embed=embed)


bot.run(os.environ["TOKEN"])