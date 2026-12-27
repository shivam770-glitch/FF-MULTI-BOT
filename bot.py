import os
import json
import aiohttp
from aiohttp import web
import discord
from discord.ext import commands

# Render ke Environment Variable se token uthayega
BOT_TOKEN = os.environ.get("BOT_TOKEN")
API_URL = "https://apis.croxycorpdev.workers.dev/"

# Intents setup
intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

# Render Free Web Service ko active rakhne ke liye chhota web server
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
async def get_info(ctx, *, query: str = None):
    if not query:
        await ctx.send("Kripya query bhi likhein. Example: `!info test`")
        return

    wait_msg = await ctx.send("Data fetch ho raha hai, thoda wait karein...")

    try:
        async with aiohttp.ClientSession() as session:
            # Agar API ka parameter 'query' ke alawa kuch aur ho (jaise 'q' ya 'num'), toh yahan change karein
            async with session.get(API_URL, params={"query": query}, timeout=15) as response:
                if response.status != 200:
                    await wait_msg.edit(content=f"API Error: Status Code {response.status}")
                    return

                text_data = await response.text()

                try:
                    data = json.loads(text_data)
                    formatted_data = json.dumps(data, indent=2, ensure_ascii=False)
                    await wait_msg.edit(content=f"```json\n{formatted_data[:1900]}\n```")
                except ValueError:
                    await wait_msg.edit(content=text_data[:1900])

    except Exception as e:
        await wait_msg.edit(content=f"API se data laane mein error aaya:\n`{e}`")

if not BOT_TOKEN:
    print("Error: BOT_TOKEN nahi mila! Render ke Environment Variables check karein.")
else:
    bot.run(BOT_TOKEN)
