# Adaptive R&D Ecosystem Dashboard
I built this project to make research way easier. Instead of spending hours searching through different websites, you can just type in what you want to know and get a comprehensive report in minutes.

## What This Thing Actually Does

Think of it as your personal research assistant that:
- Finds the latest news articles about your topic
- Uses AI to figure out what's actually important
- Writes up a nice report with trends and insights
- Does all this while you grab coffee

## Getting Started 

### Step 1: Install the Stuff You Need
Open your terminal and run:
pip install fastapi uvicorn streamlit requests python-dotenv groq gnews

### Step 2: Get Your API Keys
You'll need two free API keys (I know, I know... but they're free!):

1. **Groq API** (for the AI magic): Go to https://console.groq.com/ and sign up
2. **GNews API** (for news): Head to https://gnews.io/ and grab a key

Once you have them, create a file called '.env' in your project folder:
GROQ_API_KEY=paste_your_groq_key_here
GNEWS_API_KEY=paste_your_gnews_key_here

### Step 3: Make Sure Everything Works
I made a test script because nobody likes surprises:
"
python test_connectivity.py
"
If it says everything's good, you're golden!

### Step 4: Fire It Up
You need to run two things:

**First, start the backend:**
"
uvicorn main:app --reload
"

**Then, in another terminal window, start the frontend:**
"
streamlit run app.py
"

### Step 5: Play Around
1. Open your browser to http://localhost:8501
2. Type something interesting like "AI in space exploration" 
3. Hit that "Generate Report" button
4. Watch the magic happen!

## How Does This Work?

It's actually pretty straightforward:
1. You ask a question
2. The system searches for recent news and data about it
3. AI reads through everything and picks out the important stuff
4. You get a nicely formatted report with insights

No PhD required to understand the results!

## What's In This Folder

```
├── main.py              # The backend (where the heavy lifting happens)
├── app.py               # The pretty interface you'll actually use
├── test_connectivity.py # Checks if your setup works
├── .env                 # Your secret API keys (you'll create this)
└── README.md           # This file you're reading right now
```

## When Things Go Wrong

**Nothing's working?**
- Run that test script again: 'python test_connectivity.py'
- Double-check your API keys in the '.env' file
- Make sure you didn't typo anything 

**Can't see the webpage?**
- Both the backend and frontend need to be running
- Check if something else is using ports 8000 or 8501

**Getting weird results?**
- Your internet might be wonky
- You might've hit your API limits 

## What Makes This Cool

- Get research done in minutes, not hours
- AI actually reads and summarizes everything for you
- Clean reports that make sense
- Easy to set up 
- Handles errors gracefully 

## The Tech Stuff 

Built with FastAPI for the backend, Streamlit for the interface, and Groq's AI models for the smart parts. Uses GNews for articles and some other APIs for extra data.

---

**Stuck?** The test script usually tells you what's wrong, but feel free to reach out if you're having trouble!

P.S. - I spent way too much time making the error messages helpful, so hopefully you won't see many of them! 
