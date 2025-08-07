from fastapi import FastAPI, HTTPException
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel
from main import RDEcosystem
import time
import os
import logging
from fastapi.responses import JSONResponse
from message_broker import Message

class GenerateResponse(BaseModel):
    research: dict
    analysis: dict
    report: str

app = FastAPI(title="R&D Agent Backend")
ecosystem = RDEcosystem()

@app.on_event("startup")
def start_agents():
    ecosystem.start()

@app.on_event("shutdown")
def stop_agents():
    ecosystem.stop()

@app.get("/generate", response_model=GenerateResponse)
def generate_report(query: str):
    try:
        data = ecosystem.research._fetch_data()
        summary = ecosystem.analysis._simple_summary(data)
        ecosystem.innovation.handle_message(
            Message(sender="ManualTrigger", content={"summary": summary})
        )
        ts = time.strftime("%Y-%m-%d %H:%M:%S")
        lines = [f"# Report for: \"{query}\"", f"*Generated at {ts}*\n"]
        lines.append("## 📰 News Articles")
        if data.get("news"):
            for art in data["news"][:8]:  
                title = art.get("title", "–")
                src = art.get("source", {}).get("name", "Unknown Source")
                url = art.get("url", "")
                description = art.get("description", "")
                if url:
                    lines.append(f"- **[{title}]({url})** — _{src}_")
                else:
                    lines.append(f"- **{title}** — _{src}_")
                
                if description:
                    lines.append(f"  {description}")
        else:
            lines.append("_No news articles found._")
        lines.append("\n## 📊 Analysis Summary")
        if summary:
            for k, v in summary.items():
                pretty_k = k.replace("_", " ").title()
                lines.append(f"- **{pretty_k}:** {v}")
        else:
            lines.append("_No analysis produced._")
        lines.append("\n## 🤖 AI-Powered Insights")
        analysis_data = ecosystem.analysis._analyze_data(data)
        ai_insights = analysis_data.get("ai_insights", "")
        if ai_insights and ai_insights != "No articles available for analysis.":
            lines.append(ai_insights)
        else:
            lines.append("_AI insights unavailable - check your Groq API configuration._")
        report_md = "\n".join(lines)
        return JSONResponse({
            "research": data,
            "analysis": summary,
            "report": report_md
        })

    except Exception as e:
        logging.exception("Error in /generate")
        raise HTTPException(status_code=500, detail=f"Failed to generate report: {str(e)}")

@app.get("/health")
def health_check():
    return {"status": "healthy", "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")}

@app.get("/test-apis")
def test_apis():
    try:
        news_data = ecosystem.research._fetch_news()
        groq_status = "not_tested"
        if news_data:
            try:
                sample_insight = ecosystem.analysis._generate_quick_insight(news_data[:2])
                groq_status = "success" if sample_insight and "unavailable" not in sample_insight else "failed"
            except Exception as e:
                groq_status = f"error: {str(e)}"
        return JSONResponse({
            "gnews_status": "success" if news_data else "failed",
            "news_count": len(news_data) if news_data else 0,
            "sample_titles": [art.get("title", "") for art in news_data[:3]] if news_data else [],
            "groq_status": groq_status
        })
    except Exception as e:
        return JSONResponse({
            "gnews_status": "error",
            "groq_status": "error", 
            "error": str(e)
        })