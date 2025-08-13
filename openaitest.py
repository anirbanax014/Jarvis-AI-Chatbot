from openai import OpenAI
from config import apikey

# Initialize OpenAI client
client = OpenAI(api_key=apikey)

# Create a chat completion
response = client.chat.completions.create(
    model="gpt-4o-mini",  # Fast and cost-effective; change to "gpt-4o" for higher quality
    messages=[
        {"role": "system", "content": "You are a helpful assistant who writes professional emails."},
        {"role": "user", "content": "Write an email to my boss for resignation?"}
    ],
    temperature=0.7,
    max_tokens=256
)

# Print only the generated text
print(response.choices[0].message.content)
