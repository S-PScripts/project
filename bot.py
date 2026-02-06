import os
from typing import List

import discord
import requests
from discord import app_commands
from dotenv import load_dotenv
from openai import OpenAI

WIKI_API_URL = "https://prison-life.fandom.com/api.php"

load_dotenv()


def search_wiki(query: str, limit: int = 3) -> List[str]:
    params = {
        "action": "query",
        "list": "search",
        "srsearch": query,
        "format": "json",
        "srlimit": limit,
    }
    response = requests.get(WIKI_API_URL, params=params, timeout=20)
    response.raise_for_status()
    data = response.json()
    return [item["title"] for item in data.get("query", {}).get("search", [])]


def fetch_page_extracts(titles: List[str]) -> List[str]:
    if not titles:
        return []
    params = {
        "action": "query",
        "prop": "extracts",
        "explaintext": True,
        "titles": "|".join(titles),
        "format": "json",
    }
    response = requests.get(WIKI_API_URL, params=params, timeout=20)
    response.raise_for_status()
    data = response.json()
    pages = data.get("query", {}).get("pages", {})
    extracts = []
    for page in pages.values():
        extract = page.get("extract", "").strip()
        if extract:
            extracts.append(extract)
    return extracts


def build_context(extracts: List[str], max_chars: int = 6000) -> str:
    joined = "\n\n".join(extracts)
    return joined[:max_chars]


def ask_ai(question: str, context: str) -> str:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not set.")

    client = OpenAI(api_key=api_key)
    system_prompt = (
        "You are a helpful assistant. Answer the question using ONLY the provided "
        "wiki context. If the answer is not in the context, say you couldn't find it."
    )
    user_prompt = (
        "Wiki context:\n"
        f"{context}\n\n"
        "Question:\n"
        f"{question}"
    )

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.2,
        max_tokens=300,
    )
    return response.choices[0].message.content.strip()


class PrisonLifeBot(discord.Client):
    def __init__(self) -> None:
        intents = discord.Intents.default()
        super().__init__(intents=intents)
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self) -> None:
        await self.tree.sync()


bot = PrisonLifeBot()


@bot.tree.command(name="ask", description="Ask questions about Prison Life using the wiki.")
@app_commands.describe(question="What do you want to know about Prison Life?")
async def ask(interaction: discord.Interaction, question: str) -> None:
    await interaction.response.defer(thinking=True)

    try:
        titles = search_wiki(question)
        extracts = fetch_page_extracts(titles)
        context = build_context(extracts)
        if not context:
            await interaction.followup.send(
                "I couldn't find anything relevant on the Prison Life wiki for that question."
            )
            return

        answer = ask_ai(question, context)
        await interaction.followup.send(answer)
    except Exception as exc:  # noqa: BLE001 - we want to surface errors gracefully
        await interaction.followup.send(f"Something went wrong while searching the wiki: {exc}")


def main() -> None:
    token = os.getenv("DISCORD_BOT_TOKEN")
    if not token:
        raise RuntimeError("DISCORD_BOT_TOKEN is not set.")
    bot.run(token)


if __name__ == "__main__":
    main()
