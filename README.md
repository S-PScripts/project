# Prison Life Discord Bot

Discord bot that answers `/ask` queries about Prison Life using the Prison Life Fandom wiki and an AI model constrained to the wiki context.

## Setup

1. Create a virtual environment and install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Create a `.env` file with your keys:

```bash
DISCORD_BOT_TOKEN=your_discord_bot_token
OPENAI_API_KEY=your_openai_api_key
```

3. Run the bot:

```bash
python bot.py
```

## Usage

Invite the bot to your server with the `applications.commands` scope. Then use:

```
/ask question: How many teams are there in Prison Life?
```
