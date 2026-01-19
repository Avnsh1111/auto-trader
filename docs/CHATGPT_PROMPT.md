# ChatGPT Prompt Structure

This document explains how the system communicates with ChatGPT for trading decisions.

## Prompt Template

The system sends structured market data to ChatGPT with specific instructions to receive actionable trading signals.

### Input Format

```json
{
  "market_data": {
    "current_time": "2024-01-16 10:30:00",
    "symbol": "BANKNIFTY",
    "ltp": 45000.50,
    "strike": 45100,
    "option_type": "CE",
    
    "technical_indicators": {
      "rsi": 65.5,
      "ema_short": 45050.25,
      "ema_long": 44900.75,
      "vwap": 44950.00,
      "supertrend": "BULLISH",
      "volume": 150000
    },
    
    "option_chain": {
      "call_oi": 50000,
      "put_oi": 45000,
      "pcr_ratio": 0.9
    },
    
    "market_context": {
      "volatility": 1.5,
      "trend": "BULLISH",
      "support": 44800,
      "resistance": 45200
    }
  }
}
```

### System Prompt

```
You are an expert quantitative trader analyzing Bank Nifty options. 
Always respond with ONLY valid JSON. No explanations, no markdown, just pure JSON.
```

### User Prompt

```
You are an expert quantitative trader analyzing Bank Nifty options.

**CRITICAL**: You must respond with ONLY valid JSON. No explanations, no markdown, just pure JSON.

**Market Data:**
- Current Time: {current_time}
- Symbol: {symbol}
- LTP: {ltp}
- Strike: {strike}
- Option Type: {option_type}

**Technical Indicators:**
- RSI: {rsi}
- EMA(9): {ema_short}
- EMA(21): {ema_long}
- SuperTrend: {supertrend}
- VWAP: {vwap}
- Volume: {volume}

**Option Chain Data:**
- Call OI: {call_oi}
- Put OI: {put_oi}
- PCR Ratio: {pcr_ratio}

**Market Context:**
- Volatility: {volatility}
- Trend: {trend}
- Support: {support}
- Resistance: {resistance}

**Task:**
Analyze the above data and provide a trading decision.

**Response Format (JSON ONLY):**
{
  "action": "BUY|SELL|HOLD",
  "confidence": 0.85,
  "reason": "Brief reason for decision",
  "risk_level": "LOW|MEDIUM|HIGH"
}

**Rules:**
1. action must be exactly one of: BUY, SELL, HOLD
2. confidence must be between 0.0 and 1.0
3. risk_level must be exactly one of: LOW, MEDIUM, HIGH
4. reason should be concise (max 100 words)
5. Consider time of day, volatility, and risk
6. Respond with ONLY the JSON object, nothing else

Provide your analysis:
```

## Expected Response Format

### Valid Response

```json
{
  "action": "BUY",
  "confidence": 0.85,
  "reason": "Strong bullish momentum indicated by RSI at 65.5, price above VWAP, and positive EMA crossover. SuperTrend confirms uptrend. PCR ratio of 0.9 shows call dominance. Risk is low given current support levels.",
  "risk_level": "LOW"
}
```

### Error Handling

If ChatGPT returns invalid JSON or fails, the system defaults to:

```json
{
  "action": "HOLD",
  "confidence": 0.0,
  "reason": "Failed to parse AI response",
  "risk_level": "HIGH"
}
```

## Decision Logic Flow

```
1. System collects market data
2. Calculates technical indicators
3. Formats structured prompt
4. Sends to ChatGPT API
5. Receives JSON response
6. Validates response structure
7. Checks confidence threshold
8. Verifies risk level acceptable
9. Makes trading decision
```

## Validation Rules

The system validates AI responses against:

1. **Structure Validation**
   - All required fields present
   - Correct data types
   - Valid enum values

2. **Business Rules**
   - Confidence >= configured threshold (default: 0.7)
   - Risk level in acceptable list (default: LOW, MEDIUM)
   - Action is actionable (BUY or SELL, not just HOLD)

3. **Safety Checks**
   - Time window validation
   - Daily limit checks
   - Position size validation

## Example Scenarios

### Scenario 1: Strong Bullish Signal

**Input:**
- RSI: 72
- EMA Short > EMA Long
- Price > VWAP
- SuperTrend: BULLISH
- PCR: 0.85

**Expected Response:**
```json
{
  "action": "BUY",
  "confidence": 0.88,
  "reason": "Multiple bullish indicators align: RSI overbought but with momentum, price above VWAP, positive EMA crossover, and SuperTrend confirmation. Low PCR suggests call buying.",
  "risk_level": "MEDIUM"
}
```

### Scenario 2: Bearish Signal

**Input:**
- RSI: 35
- EMA Short < EMA Long
- Price < VWAP
- SuperTrend: BEARISH
- PCR: 1.2

**Expected Response:**
```json
{
  "action": "SELL",
  "confidence": 0.82,
  "reason": "Clear bearish setup with RSI in oversold territory, price below VWAP, negative EMA crossover, and high PCR indicating put accumulation.",
  "risk_level": "LOW"
}
```

### Scenario 3: Unclear Signal

**Input:**
- RSI: 50
- EMA Short ≈ EMA Long
- Price ≈ VWAP
- SuperTrend: Neutral
- PCR: 1.0

**Expected Response:**
```json
{
  "action": "HOLD",
  "confidence": 0.45,
  "reason": "Market shows no clear direction. RSI neutral, indicators conflicting, PCR balanced. Best to wait for clearer signals.",
  "risk_level": "HIGH"
}
```

## Tuning AI Behavior

### Adjusting Temperature

In `.env`:
```bash
# Lower = more deterministic
OPENAI_TEMPERATURE=0.2

# Higher = more creative
OPENAI_TEMPERATURE=0.8
```

### Changing Model

```bash
# More powerful but slower/expensive
OPENAI_MODEL=gpt-4-turbo-preview

# Faster but less capable
OPENAI_MODEL=gpt-3.5-turbo
```

### Adjusting Confidence Threshold

```bash
# More conservative (fewer trades)
AI_CONFIDENCE_THRESHOLD=0.8

# More aggressive (more trades)
AI_CONFIDENCE_THRESHOLD=0.6
```

## Monitoring AI Decisions

### View AI Reasoning

Check trade details:
```bash
GET /api/trades/{trade_id}
```

Response includes:
```json
{
  "ai_confidence": 0.85,
  "ai_reason": "Full reasoning text",
  "ai_risk_level": "LOW"
}
```

### Analyze AI Performance

```sql
-- Average confidence of winning vs losing trades
SELECT 
  CASE WHEN net_pnl > 0 THEN 'Winning' ELSE 'Losing' END as trade_type,
  AVG(ai_confidence) as avg_confidence,
  AVG(net_pnl) as avg_pnl
FROM trades
WHERE ai_confidence IS NOT NULL
GROUP BY trade_type;
```

## Best Practices

1. **Test Prompts**: Experiment with different prompt formulations in paper mode
2. **Monitor Responses**: Regularly review AI reasoning for quality
3. **Adjust Thresholds**: Fine-tune confidence and risk thresholds based on results
4. **Version Control**: Track prompt changes and their impact on performance
5. **Fallback Logic**: Always have rule-based fallbacks if AI fails

## Troubleshooting

### AI Returns Invalid JSON

**Symptom**: System defaults to HOLD
**Solution**: 
- Check prompt formatting
- Verify `response_format={"type": "json_object"}` is set
- Review ChatGPT API logs

### Low Confidence Signals

**Symptom**: All trades rejected due to low confidence
**Solution**:
- Lower confidence threshold
- Improve prompt with more context
- Add more specific trading rules

### Inconsistent Decisions

**Symptom**: AI gives different signals for similar conditions
**Solution**:
- Lower temperature setting
- Add more specific constraints to prompt
- Include historical context

## Sample API Call

```python
from openai import OpenAI

client = OpenAI(api_key="your_key")

response = client.chat.completions.create(
    model="gpt-4-turbo-preview",
    messages=[
        {
            "role": "system",
            "content": "You are a quantitative trading expert. Always respond with valid JSON only."
        },
        {
            "role": "user",
            "content": prompt_text
        }
    ],
    temperature=0.2,
    max_tokens=1000,
    response_format={"type": "json_object"}
)

signal = json.loads(response.choices[0].message.content)
```

## Cost Considerations

- **GPT-4 Turbo**: ~$0.01 per request
- **GPT-3.5 Turbo**: ~$0.001 per request

For 10 trades/day × 20 trading days:
- GPT-4: ~$2/month
- GPT-3.5: ~$0.20/month

Choose based on your accuracy requirements vs. budget.

---

**Note**: This is a living document. Update based on your findings and optimizations.
