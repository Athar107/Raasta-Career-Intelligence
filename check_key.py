import os
from dotenv import load_dotenv

load_dotenv()
key = os.getenv("GROQ_API_KEY")

print("Key mili:", bool(key))
if key:
    print("Length:", len(key))
    print("Shuru:", key[:4])
    print("Quotes ya space hai:", key != key.strip().strip('"').strip("'"))