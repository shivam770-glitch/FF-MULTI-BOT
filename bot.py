import discord
from discord.ext import commands
import aiohttp
import json

# Apna Discord Bot Token yahan daalein (Discord Developer Portal se milega)
BOT_TOKEN = "YAHAN_APNA_DISCORD_BOT_TOKEN_DAALEIN"

# Aapka API Base URL
API_URL = "https://apis.croxycorpdev.workers.dev/"

# Intents setup (Message padhne ke liye zaroori hai)
intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    print(f"Bot online ho gaya hai: {bot.user}")

@bot.command(name="info")
async def get_info(ctx, *, query: str = None):
    if not query:
        await ctx.send("Kripya query bhi likhein. Example: `!info test`")
        return

    wait_msg = await ctx.send("Data fetch ho raha hai, thoda wait karein...")

    try:
        async with aiohttp.ClientSession() as session:
            # Agar aapke API ka parameter 'query' ke alawa kuch aur hai (jaise 'q' ya 'num'), toh yahan change karein
            async with session.get(API_URL, params={"query": query}, timeout=15) as response:
                if response.status != 200:
                    await wait_msg.edit(content=f"API Error: Status Code {response.status}")
                    return

                text_data = await response.text()

                # Agar API JSON return karti hai toh clean format mein dikhayega
                try:
                    data = json.loads(text_data)
                    formatted_data = json.dumps(data, indent=2, ensure_ascii=False)
                    # Discord mein ek message ki limit 2000 characters hoti hai
                    await wait_msg.edit(content=f"```json\n{formatted_data[:1900]}\n```")
                except ValueError:
                    await wait_msg.edit(content=text_data[:1900])

    except Exception as e:
        await wait_msg.edit(content=f"API se data laane mein error aaya:\n`{e}`")

bot.run(BOT_TOKEN)