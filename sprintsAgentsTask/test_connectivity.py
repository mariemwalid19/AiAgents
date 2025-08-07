import os
import requests
import json
from dotenv import load_dotenv

def test_environment_variables():
    load_dotenv()
    
    groq_key = os.getenv("GROQ_API_KEY")
    gnews_key = os.getenv("GNEWS_API_KEY")
    
    print("=== Environment Variables Test ===")
    print(f"GROQ_API_KEY: {'Set' if groq_key else 'Not set'}")
    print(f"GNEWS_API_KEY: {'Set' if gnews_key else 'Not set'}")
    
    if groq_key:
        print(f"GROQ key length: {len(groq_key)} characters")
    if gnews_key:
        print(f"GNews key length: {len(gnews_key)} characters")
    return groq_key, gnews_key

def test_network_connectivity():
    print("\nNetwork Connectivity Test")
    try:
        resp = requests.get("https://httpbin.org/ip", timeout=10)
        print(f"Basic internet test: Status {resp.status_code}")
        if resp.status_code == 200:
            print(f"Your IP: {resp.json().get('origin', 'Unknown')}")
    except Exception as e:
        print(f"Basic internet test: Failed - {e}")
        return False
    return True

def test_gnews_api(api_key):
    print("\nGNews API Test")
    
    if not api_key:
        print("No API key provided")
        return False

    url = "https://gnews.io/api/v4/search"
    params = {
        "token": api_key,
        "q": "technology",
        "lang": "en",
        "max": 3
    }
    
    try:
        resp = requests.get(url, params=params, timeout=15)
        print(f"GNews API Status: {resp.status_code}")
        
        if resp.status_code == 200:
            data = resp.json()
            articles = data.get("articles", [])
            print(f"Successfully fetched {len(articles)} articles")
            
            for i, article in enumerate(articles[:2], 1):
                title = article.get("title", "No title")[:50]
                print(f"  {i}. {title}...")
            return True
            
        elif resp.status_code == 403:
            print("API Key is invalid or rate limit exceeded")
            print("  - Check if your GNews API key is correct")
            print("  - Verify your account status on gnews.io")
            
        elif resp.status_code == 429:
            print("Rate limit exceeded")
            print("  - Wait before making more requests")
            
        else:
            print(f"Unexpected status code: {resp.status_code}")
            print(f"Response: {resp.text[:200]}...")
            
    except requests.exceptions.ConnectionError:
        print("Connection failed - check your internet connection")
    except requests.exceptions.Timeout:
        print("Request timed out - try again later")
    except Exception as e:
        print(f"Unexpected error: {e}")
    return False

def test_groq_api(api_key):
    print("\nGroq Cloud API Test")
    
    if not api_key:
        print("No Groq API key provided")
        return False
    
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    data = {
        "messages": [
            {
                "role": "system",
                "content": "You are a helpful assistant."
            },
            {
                "role": "user",
                "content": "Briefly explain what artificial intelligence is in one sentence."
            }
        ],
        "model": "llama3-8b-8192",
        "temperature": 0.3,
        "max_tokens": 100
    }
    
    try:
        resp = requests.post(url, headers=headers, json=data, timeout=30)
        print(f"Groq API Status: {resp.status_code}")
        
        if resp.status_code == 200:
            result = resp.json()
            ai_response = result["choices"][0]["message"]["content"].strip()
            print(f"Groq API working correctly")
            print(f"Sample response: {ai_response[:100]}...")
            return True
            
        elif resp.status_code == 401:
            print("Groq API authentication failed")
            print("  - Check if your Groq API key is correct")
            print("  - Visit https://console.groq.com/ to verify your key")
            
        elif resp.status_code == 429:
            print("Groq API rate limit exceeded")
            
        else:
            print(f"Unexpected Groq API status: {resp.status_code}")
            print(f"Response: {resp.text[:200]}...")
            
    except requests.exceptions.ConnectionError:
        print("Connection failed to Groq API")
    except requests.exceptions.Timeout:
        print("Groq API request timed out")
    except Exception as e:
        print(f"Unexpected Groq API error: {e}")
    
    return False

def main():
    print("Running API Connectivity Tests...\n")
    
    groq_key, gnews_key = test_environment_variables()
    if not test_network_connectivity():
        print("\nNetwork connectivity failed. Please check your internet connection")
        return
    
    gnews_success = test_gnews_api(gnews_key)
    groq_success = test_groq_api(groq_key)
    
    print("\n" + "="*40)
    print("SUMMARY")
    print("="*40)
    
    if gnews_success and groq_success:
        print("All tests passed! Your setup should work correctly")
        print("You can now run your R&D ecosystem with AI-powered insights")
    else:
        print("Some tests failed. Please fix the issues above before running your application")
        
        print("\nTroubleshooting Tips:")
        if not gnews_success:
            print("GNews Issues:")
            print("   - Verify your API key at https://gnews.io/")
            print("   - Check if you have remaining quota")
        if not groq_success:
            print("Groq Issues:")
            print("   - Get your API key from https://console.groq.com/")
            print("   - Make sure the key has proper permissions")
        print("General:")
        print("   - Make sure your .env file is in the correct directory")
        print("   - Check your internet connection and firewall settings")
        print("   - Try running: pip install requests python-dotenv")

if __name__ == "__main__":
    main()