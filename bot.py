import os
import aiohttp
from aiohttp import web
import discord
from discord.ext import commands

BOT_TOKEN = os.environ.get("BOT_TOKEN")
BASE_URL = "https://apis.croxycorpdev.workers.dev"

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

# Render Free Web Service ke liye chhota web server
async def handle(request):
    return web.Response(text="Bot is running!")

async def start_webserver():
    app = web.Application()
    app.router.add_get("/", handle)
    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.environ.get("PORT", 8080))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()
    print(f"Web server port {port} par chal raha hai.")

@bot.event
async def on_ready():
    print(f"Bot online ho gaya hai: {bot.user}")
    bot.loop.create_task(start_webserver())

@bot.command(name="info")
async def get_info(ctx, uid: str = None):
    if not uid or not uid.isdigit():
        await ctx.send("Kripya sahi UID likhein. Example: `!info 9587771520`")
        return

    wait_msg = await ctx.send(f"UID `{uid}` ka data fetch ho raha hai...")

    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(f"{BASE_URL}/info", params={"uid": uid}, timeout=15) as response:
                if response.status != 200:
                    await wait_msg.edit(content=f"API Error: Status Code {response.status}")
                    return

                data = await response.json()

                if data.get("error"):
                    await wait_msg.edit(content="Player nahi mila ya API se error aaya.")
                    return

                player = data.get("playerData", {})
                social = data.get("socialInfo", {})
                guild = data.get("guildInfo", {})
                credit = data.get("creditScoreInfo", {})

                nickname = player.get("nickname", "Unknown")
                region = player.get("region", "N/A")
                level = player.get("level", "N/A")
                exp = player.get("exp", "N/A")
                likes = player.get("liked", "N/A")
                badges = player.get("badgeCnt", "N/A")
                br_rank = player.get("rank", "N/A")
                br_pts = player.get("rankingPoints", "N/A")
                cs_rank = player.get("csRank", "N/A")
                cs_pts = player.get("csRankingPoints", "N/A")
                credit_score = credit.get("creditScore", "N/A")
                signature = social.get("signature", "No Signature")
                guild_name = guild.get("guildName", "No Guild")

                # Timestamps ko Discord ke readable format mein convert karna
                create_at = player.get("createAt")
                last_login = player.get("lastLoginAt")
                created_str = f"<t:{create_at}:D>" if create_at else "N/A"
                login_str = f"<t:{last_login}:R>" if last_login else "N/A"

                embed = discord.Embed(
                    title=f"🔥 {nickname} ({uid})",
                    description=f"**Bio:** `{signature}`",
                    color=discord.Color.blue()
                )

                embed.add_field(
                    name="👤 Basic Info",
                    value=(
                        f"**Region:** {region}\n"
                        f"**Level:** {level} (EXP: {exp})\n"
                        f"**Likes:** ❤️ {likes}\n"
                        f"**Badges:** 🏅 {badges}"
                    ),
                    inline=True
                )

                embed.add_field(
                    name="🏆 Rank & Stats",
                    value=(
                        f"**BR Rank:** {br_rank} ({br_pts} pts)\n"
                        f"**CS Rank:** {cs_rank} ({cs_pts} pts)\n"
                        f"**Credit Score:** {credit_score}\n"
                        f"**Guild:** {guild_name}"
                    ),
                    inline=True
                )

                embed.add_field(
                    name="🕒 Account Activity",
                    value=f"**Created:** {created_str} | **Last Login:** {login_str}",
                    inline=False
                )

                # Profile Card Image lagana
                profile_card = data.get("profile_card_url")
                if profile_card:
                    embed.set_image(url=f"{BASE_URL}{profile_card}")

                embed.set_footer(text=f"Version: {player.get('releaseVersion', 'N/A')} • Outfit dekhne ke liye: !outfit {uid}")

                await wait_msg.edit(content=None, embed=embed)

    except Exception as e:
        await wait_msg.edit(content=f"Data fetch karne mein error aaya:\n`{e}`")

@bot.command(name="outfit")
async def get_outfit(ctx, uid: str = None):
    if not uid or not uid.isdigit():
        await ctx.send("Kripya sahi UID likhein. Example: `!outfit 9587771520`")
        return

    embed = discord.Embed(
        title=f"👕 Outfit Card - {uid}",
        color=discord.Color.purple()
    )
    embed.set_image(url=f"{BASE_URL}/outfit?uid={uid}")
    await ctx.send(embed=embed)

if not BOT_TOKEN:
    print("Error: BOT_TOKEN nahi mila! Render ke Environment Variables check karein.")
else:
    bot.run(BOT_TOKEN)
