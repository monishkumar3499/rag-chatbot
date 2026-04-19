import httpx
import feedparser
import asyncio
from bs4 import BeautifulSoup
from typing import List, Dict

class RetrievalManager:
    def __init__(self):
        self.sources = {
            "google_news": "https://news.google.com/rss/search?q={query}&hl=en-US&gl=US&ceid=US:en",
            "techcrunch": "https://techcrunch.com/category/artificial-intelligence/feed/",
            "product_hunt": "https://www.producthunt.com/feed",
            "github": "https://github-trending-api.waningmoon.com/repositories?language=python&since=daily" # Example trending API or I can scrape
        }

    async def fetch_rss(self, url: str) -> List[Dict]:
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(url, timeout=10.0)
                feed = feedparser.parse(response.text)
                results = []
                for entry in feed.entries[:10]:
                    results.append({
                        "title": entry.get("title", ""),
                        "summary": BeautifulSoup(entry.get("summary", ""), "html.parser").get_text(),
                        "url": entry.get("link", ""),
                        "source": "RSS Feed"
                    })
                return results
        except Exception as e:
            print(f"Error fetching RSS {url}: {e}")
            return []

    async def search_google_news(self, query: str) -> List[Dict]:
        url = self.sources["google_news"].format(query=query.replace(" ", "+"))
        return await self.fetch_rss(url)

    async def fetch_techcrunch(self) -> List[Dict]:
        results = await self.fetch_rss(self.sources["techcrunch"])
        for r in results: r["source"] = "TechCrunch"
        return results

    async def fetch_product_hunt(self) -> List[Dict]:
        results = await self.fetch_rss(self.sources["product_hunt"])
        # Filter for AI if possible, or just return top
        for r in results: r["source"] = "Product Hunt"
        return results

    async def get_all_results(self, query: str, variations: List[str]) -> List[Dict]:
        tasks = []
        # Basic query search
        tasks.append(self.search_google_news(query))
        # Search variations
        for v in variations:
            tasks.append(self.search_google_news(v))
        
        # Add static feeds
        tasks.append(self.fetch_techcrunch())
        tasks.append(self.fetch_product_hunt())
        
        all_results = await asyncio.gather(*tasks)
        
        # Flatten and Deduplicate
        seen_urls = set()
        unique_results = []
        for res_list in all_results:
            for item in res_list:
                if item["url"] not in seen_urls:
                    seen_urls.add(item["url"])
                    unique_results.append(item)
        
        return unique_results
