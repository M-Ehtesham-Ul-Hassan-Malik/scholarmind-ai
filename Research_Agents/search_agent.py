from agents import Agent, function_tool
from bs4 import BeautifulSoup
import requests


@function_tool
def url_scraper(url: str) -> str:
    """
    Scrapes a website for its contents given a URL.
    Returns cleaned text up to 5000 characters.
    """
    try:
        headers = {
            'User-Agent': (
                'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
                'AppleWebKit/537.36 (KHTML, like Gecko) '
                'Chrome/91.0.4472.124 Safari/537.36'
            )
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()

        # Parse HTML and clean text
        soup = BeautifulSoup(response.text, 'html.parser')
        for script in soup(["script", "style"]):
            script.extract()
        text = soup.get_text(separator=' ', strip=True)
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = ' '.join(chunk for chunk in chunks if chunk)
        return text[:5000] if len(text) > 5000 else text

    except Exception as e:
        return f"Failed to scrape content from {url}: {str(e)}"


# Define the actual Agent instance
search_agent = Agent(
    name="Search Agent",
    instructions=(
        "You are a research assistant. Given a URL and its title, "
        "analyze the content and produce a concise 2-3 paragraph summary. "
        "Capture key points and main ideas without fluff or commentary. "
        "Focus only on relevant, factual information."
    ),
    model="gpt-4o-mini",
    tools=[url_scraper],
)

# Explicitly export the Agent
__all__ = ["search_agent"]
