import os
import requests
import json
from dotenv import load_dotenv

def test_groq_models():
    load_dotenv()
    
    groq_key = os.getenv("GROQ_API_KEY")
    
    if not groq_key:
        print("GROQ_API_KEY not found in environment variables")
        return
    
    print(f"Using API Key: {groq_key[:10]}...{groq_key[-4:]}")
    
    models_to_test = [
        "llama3-8b-8192",
        "llama3-70b-8192", 
        "mixtral-8x7b-32768",
        "gemma-7b-it"
    ]
    
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {groq_key}",
        "Content-Type": "application/json"
    }
    
    test_prompt = """Analyze these news articles:

1. AI Research Advances in Environmental Monitoring
   Source: Tech News
   Summary: New AI technologies are revolutionizing environmental monitoring and climate research

2. Machine Learning for Climate Change Solutions  
   Source: Science Daily
   Summary: Researchers develop ML algorithms to predict and mitigate climate change impacts

Provide a brief analysis of the main trends"""
    
    for model in models_to_test:
        print(f"\nTesting model: {model}")
        
        data = {
            "messages": [
                {
                    "role": "system",
                    "content": "You are a technology analyst. Provide concise insights"
                },
                {
                    "role": "user", 
                    "content": test_prompt
                }
            ],
            "model": model,
            "temperature": 0.3,
            "max_tokens": 200
        }
        
        try:
            response = requests.post(url, headers=headers, json=data, timeout=30)
            
            print(f"   Status Code: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                ai_response = result["choices"][0]["message"]["content"].strip()
                print(f"   SUCCESS! Model works")
                print(f"   Sample response: {ai_response[:100]}...")
                return model  
                
            else:
                error_details = response.text[:300] if response.text else "No details"
                print(f"   Failed: {error_details}")
                
        except requests.exceptions.Timeout:
            print(f"Timeout")
        except Exception as e:
            print(f"   Error: {e}")
    
    print("\nNo working models found")
    return None

def test_api_limits():
    load_dotenv()
    
    groq_key = os.getenv("GROQ_API_KEY")
    if not groq_key:
        return
        
    print(f"\nTesting API limits...")
    
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {groq_key}",
        "Content-Type": "application/json"
    }
    
    data = {
        "messages": [
            {"role": "user", "content": "Say hello"}
        ],
        "model": "llama3-8b-8192",
        "max_tokens": 50
    }
    
    try:
        response = requests.post(url, headers=headers, json=data, timeout=15)
        print(f"Simple test status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"Basic API call works!")
            print(f"Response: {result['choices'][0]['message']['content']}")
        else:
            print(f"Basic test failed: {response.text}")
            
    except Exception as e:
        print(f"Basic test error: {e}")

if __name__ == "__main__":
    print("Testing Groq API Configuration...")
    
    test_api_limits()
    
    working_model = test_groq_models()
    
    if working_model:
        print(f"\nRecommended model for your app: {working_model}")
        print(f"Update your analysis_agent.py to use this model.")
    else:
        print(f"\nPlease check:")
        print(f"1. Your Groq API key is correct")
        print(f"2. Your account has active credits")  
        print(f"3. Visit https://console.groq.com/ to check account status")