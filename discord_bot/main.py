import discord
from discord.ext import commands
import os
import random
import json
from dotenv import load_dotenv

load_dotenv()
DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

# --- Persistent Data Handling ---
BALANCES_FILE = "discord_bot/balances.json"
user_balances = {}

def load_balances():
    global user_balances
    if os.path.exists(BALANCES_FILE):
        with open(BALANCES_FILE, 'r') as f:
            # Convert string keys back to int if needed, but string keys are safer
            user_balances = json.load(f)
    else:
        user_balances = {}

def save_balances():
    with open(BALANCES_FILE, 'w') as f:
        json.dump(user_balances, f, indent=4)

@bot.event
async def on_ready():
    load_balances()
    print(f'Logged in as {bot.user.name}')
    print("User balances loaded.")

# Load the Owner ID from environment variables
OWNER_ID = int(os.getenv("OWNER_ID"))

@bot.command()
async def echo(ctx, *, message: str):
    if ctx.author.id == OWNER_ID:
        await ctx.send(message)
    else:
        await ctx.send("You do not have permission to use this command.")

@bot.command()
@commands.cooldown(1, 120, commands.BucketType.user)  # 1 use per 2 minutes per user
async def hunt(ctx):
    user_id = str(ctx.author.id)
    if user_id not in user_balances:
        user_balances[user_id] = 0

    earnings = random.randint(100, 500)
    user_balances[user_id] += earnings
    save_balances()
    await ctx.send(f"You went hunting and found {earnings} cowoncy! 🐮")

@bot.command()
async def balance(ctx):
    user_id = str(ctx.author.id)
    bal = user_balances.get(user_id, 0)
    await ctx.send(f"You have {bal} cowoncy. 💰")

@bot.command()
async def coinflip(ctx, amount: int, choice: str):
    user_id = str(ctx.author.id)
    bal = user_balances.get(user_id, 0)
    choice = choice.lower()

    if choice not in ["heads", "tails"]:
        await ctx.send("Please choose either 'heads' or 'tails'.")
        return

    if amount <= 0:
        await ctx.send("You must bet a positive amount.")
        return

    if bal < amount:
        await ctx.send("You don't have enough cowoncy to make that bet.")
        return

    result = random.choice(["heads", "tails"])
    if result == choice:
        user_balances[user_id] += amount
        await ctx.send(f"It was {result}! You won {amount} cowoncy! 🎉")
    else:
        user_balances[user_id] -= amount
        await ctx.send(f"It was {result}. You lost {amount} cowoncy. 😢")
    save_balances()

@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandOnCooldown):
        await ctx.send(f"This command is on cooldown. Try again in {error.retry_after:.2f} seconds.")
    else:
        # Re-raise the error if it's not a cooldown error
        raise error

bot.run(DISCORD_TOKEN)
