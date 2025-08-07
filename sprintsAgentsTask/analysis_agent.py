import logging
import time
import os
import requests
import json
from message_broker import Message, MessageBroker
from collections import Counter
import re
from dotenv import load_dotenv

load_dotenv()

GROQ_KEY = os.getenv("GROQ_API_KEY")
log = logging.getLogger("AnalysisAgent")

class AnalysisAgent:
    def __init__(self, broker: MessageBroker):
        self.broker = broker
        self.running = False
        broker.register("AnalysisAgent", self.handle_message)

    def run(self):
        self.running = True
        log.info("AnalysisAgent is idle, waiting for data…")
        while self.running:
            time.sleep(1) 

    def stop(self):
        self.running = False

    def handle_message(self, message: Message):
        if message.sender == "ResearchAgent":
            data = message.content.get("data", {})
            log.info("Got data, analyzing…")
            analysis = self._analyze_data(data)
            analysis_msg = Message(sender="AnalysisAgent", content={"analysis": analysis})
            self.broker.publish(analysis_msg)

    def _analyze_data(self, data):
        news_articles = data.get("news", [])
        base_analysis = {
            "total_articles": len(news_articles),
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        }
        if news_articles:
            sources = [art.get("source", {}).get("name", "Unknown") for art in news_articles if art.get("source")]
            source_counts = Counter(sources)
            base_analysis["top_sources"] = dict(source_counts.most_common(3))
            keywords = self._extract_keywords_from_articles(news_articles)
            base_analysis["top_keywords"] = keywords[:10]
            titles = [art.get("title", "") for art in news_articles if art.get("title")]
            if titles:
                avg_title_length = sum(len(title) for title in titles) / len(titles)
                base_analysis["avg_title_length"] = round(avg_title_length, 2)
            articles_with_urls = sum(1 for art in news_articles if art.get("url"))
            base_analysis["articles_with_urls"] = articles_with_urls
            ai_insights = self._generate_ai_insights(news_articles)
            base_analysis["ai_insights"] = ai_insights
        else:
            base_analysis.update({
                "top_sources": {},
                "top_keywords": [],
                "avg_title_length": 0,
                "articles_with_urls": 0,
                "ai_insights": "No articles available for analysis."
            })
        log.info(f"Analysis complete: {base_analysis['total_articles']} articles analyzed")
        return base_analysis

    def _generate_ai_insights(self, news_articles):
        if not GROQ_KEY:
            log.error("GROQ_API_KEY not set")
            return "AI insights unavailable - Groq API key not configured."
        if not news_articles:
            return "No articles available for AI analysis."
        articles_text = []
        for i, article in enumerate(news_articles[:8], 1):  
            title = article.get("title", "No title")
            description = article.get("description", "No description")
            source = article.get("source", {}).get("name", "Unknown source")
            articles_text.append(f"{i}. {title}\n   Source: {source}\n   Summary: {description}\n")
        combined_text = "\n".join(articles_text)
        prompt = f"""Analyze the following news articles and provide intelligent insights: {combined_text}
        Please provide a comprehensive analysis that includes:
        1. Main themes and trends identified
        2. Key technological developments mentioned
        3. Market implications or business impact
        4. Emerging patterns or concerns
        5. Overall sentiment (positive, negative, neutral) with reasoning
        6. Predictions or future implications based on the content
        Keep the analysis concise but insightful (maximum 300 words). Focus on actionable insights and meaningful patterns."""
        try:
            url = "https://api.groq.com/openai/v1/chat/completions"
            headers = {
                "Authorization": f"Bearer {GROQ_KEY}",
                "Content-Type": "application/json"
            }
            data = {
                "messages": [
                    {
                        "role": "system", 
                        "content": "You are an expert technology and business analyst. Provide clear, concise, and actionable insights from news data."
                    },
                    {
                        "role": "user", 
                        "content": prompt
                    }
                ],
                "model": "llama3-8b-8192",  
                "temperature": 0.3,
                "max_tokens": 400
            }
            response = requests.post(url, headers=headers, json=data, timeout=30)
            if response.status_code == 200:
                result = response.json()
                ai_insights = result["choices"][0]["message"]["content"].strip()
                log.info("[OK] AI insights generated successfully using Groq")
                return ai_insights
            elif response.status_code == 401:
                log.error("[ERROR] Groq API authentication failed - check your API key")
                return "AI insights unavailable - authentication failed."
            elif response.status_code == 429:
                log.error("[ERROR] Groq API rate limit exceeded")
                return "AI insights temporarily unavailable - rate limit exceeded."
            else:
                log.error(f"[ERROR] Groq API error: {response.status_code}")
                error_text = response.text[:200] if response.text else "No error details"
                log.error(f"[ERROR] Response details: {error_text}")
                return f"AI insights unavailable - API error {response.status_code}."
        except requests.exceptions.Timeout:
            log.error("[ERROR] Groq API request timed out")
            return "AI insights unavailable - request timeout."
        except requests.exceptions.ConnectionError:
            log.error("[ERROR] Failed to connect to Groq API")
            return "AI insights unavailable - connection failed."
        except Exception as e:
            log.error(f"[ERROR] Unexpected error calling Groq API: {str(e)}")
            return "AI insights unavailable - unexpected error occurred."

    def _extract_keywords_from_articles(self, articles):
        all_text = []
        for art in articles:
            title = art.get("title", "")
            description = art.get("description", "")
            all_text.append(f"{title} {description}")
        return self._extract_keywords(" ".join(all_text))

    def _extract_keywords(self, text):
        text = re.sub(r'[^\w\s]', ' ', text.lower())
        words = text.split()
        stop_words = {
            'the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with',
            'by', 'from', 'up', 'about', 'into', 'through', 'during', 'before',
            'after', 'above', 'below', 'between', 'among', 'is', 'are', 'was',
            'were', 'been', 'be', 'have', 'has', 'had', 'do', 'does', 'did',
            'will', 'would', 'could', 'should', 'may', 'might', 'must', 'can',
            'this', 'that', 'these', 'those', 'a', 'an', 'as', 'it', 'its'
        }
        filtered_words = [word for word in words if len(word) >= 3 and word not in stop_words]
        word_counts = Counter(filtered_words)
        return [word for word, count in word_counts.most_common()]

    def _simple_summary(self, data):
        news_articles = data.get("news", [])
        summary = {
            "article_count": len(news_articles),
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        }
        if news_articles:
            sources = [art.get("source", {}).get("name", "Unknown") for art in news_articles if art.get("source")]
            if sources:
                most_common_source = Counter(sources).most_common(1)[0]
                summary["primary_source"] = f"{most_common_source[0]} ({most_common_source[1]} articles)"
            all_titles = " ".join([art.get("title", "") for art in news_articles]).lower()
            tech_keywords = ["ai", "artificial intelligence", "machine learning", "technology", "digital", "innovation"]
            found_keywords = [keyword for keyword in tech_keywords if keyword in all_titles]
            if found_keywords:
                summary["tech_focus"] = f"Contains {', '.join(found_keywords[:3])}"
            if GROQ_KEY:
                try:
                    quick_insight = self._generate_quick_insight(news_articles[:3])
                    summary["ai_summary"] = quick_insight
                except Exception as e:
                    log.error(f"Failed to generate quick AI summary: {e}")
                    summary["ai_summary"] = "Quick AI summary unavailable"
        return summary
    
    def _generate_quick_insight(self, articles):
        if not articles or not GROQ_KEY:
            return "No quick insight available"
        titles = " | ".join([art.get("title", "") for art in articles[:3]])
        prompt = f"""Based on these news headlines, provide ONE concise sentence summarizing the main trend or theme:
        Headlines: {titles}
        Response format: One clear sentence describing the main trend, development, or theme."""
        try:
            url = "https://api.groq.com/openai/v1/chat/completions"
            headers = {
                "Authorization": f"Bearer {GROQ_KEY}",
                "Content-Type": "application/json"
            }
            data = {
                "messages": [
                    {"role": "user", "content": prompt}
                ],
                "model": "llama3-8b-8192",  
                "temperature": 0.2,
                "max_tokens": 100
            }
            response = requests.post(url, headers=headers, json=data, timeout=15)
            if response.status_code == 200:
                result = response.json()
                return result["choices"][0]["message"]["content"].strip()
            else:
                return "Quick insight unavailable"
        except Exception:
            return "Quick insight unavailable"