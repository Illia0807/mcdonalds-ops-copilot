import os
from dotenv import load_dotenv
from groq import Groq

# 1. Load variables from .env
load_dotenv()
api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    print("❌ Error: API key not found in .env file!")
else:
    print("✅ API key found. Connecting to Groq...")
    
    try:
        # 2. Initialize the client
        client = Groq(api_key=api_key)

        # 3. Make a test request in Hebrew (checking encoding and model)
        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {
                    "role": "user", 
                    "content": "שלום! האם אתה שומע אותי? תענה בקיצור בעברית."
                }
            ],
        )

        # 4. We display the answer
        print("\n--- Answer from the model ---")
        print(completion.choices[0].message.content)
        print("-----------------------")
        print("\n🚀 All is working perfectly!")

    except Exception as e:
        print(f"\n❌ Error occurred while making the request: {e}")