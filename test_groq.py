from groq import Groq
import os
from env_utils import get_env_var

def test_groq():
    api_key = get_env_var("GROQ_API_KEY")
    base_url = get_env_var("LLM_API_BASE")
    model = get_env_var("LLM_MODEL") or "llama3-70b-8192"
    
    print(f"Testing with model: {model}")
    print(f"Base URL: {base_url}")
    print(f"Key starts with: {api_key[:10]}... (Length: {len(api_key)})")
    
    # Only specify base_url if it's custom
    if base_url and "api.groq.com" not in base_url:
        client = Groq(api_key=api_key, base_url=base_url)
    else:
        client = Groq(api_key=api_key)
        
    try:
        completion = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": "Hello, this is a test. Reply with 'Success!'"}]
        )
        print(f"Response: {completion.choices[0].message.content}")
    except Exception as e:
        print(f"FAILED: {e}")

if __name__ == "__main__":
    test_groq()
