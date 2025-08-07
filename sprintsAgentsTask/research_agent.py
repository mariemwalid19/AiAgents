import os
import time, logging, threading, requests
from message_broker import Message, MessageBroker
from dotenv import load_dotenv

load_dotenv()

GROQ_KEY = os.getenv("GROQ_API_KEY")
GNEWS_KEY = os.getenv("GNEWS_API_KEY")

log = logging.getLogger("ResearchAgent")

class ResearchAgent:
    def __init__(self, broker: MessageBroker, fetch_interval: int = 30):
        self.broker = broker
        self.interval = fetch_interval
        self.running = False
        broker.register("ResearchAgent", self.handle_message)

    def run(self):
        self.running = True
        log.info(f"Starting data fetch every {self.interval}s")
        
        if not self._test_connectivity():
            log.error("Network connectivity failed - data fetching will not work")
        
        cycle = 0
        while self.running:
            cycle += 1
            log.info(f"Cycle {cycle}: fetching data…")
            data = self._fetch_data()
            msg = Message(sender="ResearchAgent", content={"data": data})
            self.broker.publish(msg)
            time.sleep(self.interval)

    def stop(self):
        self.running = False

    def handle_message(self, message: Message):
        pass

    def _test_connectivity(self):
        import socket
        try:
            socket.gethostbyname('google.com')
            log.info("[OK] Internet connectivity: OK")
            
            socket.gethostbyname('gnews.io')
            log.info("[OK] GNews DNS resolution: OK")
            
            return True
        except socket.gaierror as e:
            log.error(f"[ERROR] Network connectivity issue: {e}")
            return False

    def _fetch_news(self):
        if not GNEWS_KEY:
            log.error("GNEWS_API_KEY not set")
            return self._get_fallback_news()
        
        url = "https://gnews.io/api/v4/search"
        params = {
            "token": GNEWS_KEY,
            "q": "latest technology AI",
            "lang": "en",
            "max": 10
        }
        try:
            resp = requests.get(url, params=params, timeout=10)
            resp.raise_for_status()
            articles = resp.json().get("articles", [])
            log.info(f"[OK] Fetched {len(articles)} news articles")
            return articles
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 403:
                log.error("[ERROR] GNews API key is invalid or exceeded rate limit")
            else:
                log.error(f"[ERROR] HTTP error {e.response.status_code} for GNews API")
            return self._get_fallback_news()
        except requests.exceptions.ConnectionError:
            log.error("[ERROR] Network connection failed for GNews API")
            return self._get_fallback_news()
        except Exception as e:
            log.error(f"[ERROR] Failed to fetch from GNews: {str(e)}")
            return self._get_fallback_news()

    def _get_fallback_news(self):
        return [
            {
                "title": "AI Research Advances in Environmental Monitoring",
                "url": "https://example.com/ai-environment",
                "source": {"name": "Tech News"},
                "publishedAt": "2025-08-07T00:00:00Z",
                "description": "New AI technologies are revolutionizing environmental monitoring and climate research."
            },
            {
                "title": "Machine Learning for Climate Change Solutions",
                "url": "https://example.com/ml-climate", 
                "source": {"name": "Science Daily"},
                "publishedAt": "2025-08-07T00:00:00Z",
                "description": "Researchers develop ML algorithms to predict and mitigate climate change impacts."
            },
            {
                "title": "Green Technology Innovation in Data Centers",
                "url": "https://example.com/green-datacenters",
                "source": {"name": "Environmental Tech"},
                "publishedAt": "2025-08-07T00:00:00Z",
                "description": "New sustainable approaches to reduce data center energy consumption."
            }
        ]
        
    def _fetch_data(self):
        return {
            "news": self._fetch_news(),
        }