#!/bin/bash
# Test OpenAI API Key
# Replace YOUR_API_KEY with your actual OpenAI API key

echo "=========================================="
echo "Testing OpenAI API Key"
echo "=========================================="
echo ""

# Get your API key from .env
if [ -f .env ]; then
    API_KEY=$(grep OPENAI_API_KEY .env | cut -d '=' -f2)
    echo "API Key found in .env: ${API_KEY:0:20}..."
else
    echo "Error: .env file not found"
    exit 1
fi

if [ -z "$API_KEY" ]; then
    echo "Error: OPENAI_API_KEY is empty in .env file"
    exit 1
fi

echo ""
echo "Testing with gpt-4o-mini model..."
echo ""

# Test API call
curl https://api.openai.com/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $API_KEY" \
  -d '{
    "model": "gpt-4o-mini",
    "messages": [
      {
        "role": "system",
        "content": "You are a helpful assistant."
      },
      {
        "role": "user",
        "content": "Say hello"
      }
    ],
    "max_tokens": 50,
    "temperature": 0.7
  }'

echo ""
echo ""
echo "=========================================="
echo "Test Complete"
echo "=========================================="
