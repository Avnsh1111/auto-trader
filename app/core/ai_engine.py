"""
AI Engine using ChatGPT for trading signal generation
Sends market data and receives trading decisions in JSON format
"""

import logging
import json
from typing import Dict, Any, Optional
from openai import OpenAI
from app.config import settings

logger = logging.getLogger(__name__)


class AIEngine:
    """ChatGPT-based trading signal generator"""
    
    def __init__(self):
        """Initialize OpenAI client"""
        self.client: Optional[OpenAI] = None
        
        if settings.openai_api_key:
            try:
                self.client = OpenAI(api_key=settings.openai_api_key)
                logger.info("OpenAI client initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize OpenAI client: {e}")
    
    def build_prompt(self, market_data: Dict[str, Any]) -> str:
        """
        Build structured prompt for ChatGPT
        
        Args:
            market_data: Dictionary containing market indicators
            
        Returns:
            Formatted prompt string
        """
        prompt = f"""You are an expert quantitative trader analyzing Bank Nifty options.

**CRITICAL**: You must respond with ONLY valid JSON. No explanations, no markdown, just pure JSON.

**Market Data:**
- Current Time: {market_data.get('current_time')}
- Symbol: {market_data.get('symbol')}
- LTP: {market_data.get('ltp')}
- Strike: {market_data.get('strike')}
- Option Type: {market_data.get('option_type')}

**Technical Indicators:**
- RSI: {market_data.get('rsi')}
- EMA(9): {market_data.get('ema_short')}
- EMA(21): {market_data.get('ema_long')}
- SuperTrend: {market_data.get('supertrend')}
- VWAP: {market_data.get('vwap')}
- Volume: {market_data.get('volume')}

**Option Chain Data:**
- Call OI: {market_data.get('call_oi')}
- Put OI: {market_data.get('put_oi')}
- PCR Ratio: {market_data.get('pcr_ratio')}

**Market Context:**
- Volatility: {market_data.get('volatility')}
- Trend: {market_data.get('trend')}
- Support: {market_data.get('support')}
- Resistance: {market_data.get('resistance')}

**Current Position Status:**
- Looking For: {market_data.get('looking_for', 'ENTRY')}
- Has Open Position: {market_data.get('has_position', False)}

**Task:**
{self._get_task_instruction(market_data)}

**Response Format (JSON ONLY):**
{{
  "action": "{self._get_allowed_actions(market_data)}",
  "confidence": 0.85,
  "reason": "Brief reason for decision",
  "risk_level": "LOW|MEDIUM|HIGH"
}}

**Rules:**
1. action must be exactly one of: BUY, SELL, HOLD
2. confidence must be between 0.0 and 1.0
3. risk_level must be exactly one of: LOW, MEDIUM, HIGH
4. reason should be concise (max 100 words)
5. Consider time of day, volatility, and risk
6. Respond with ONLY the JSON object, nothing else

Provide your analysis:"""
        
        return prompt
    
    def _get_task_instruction(self, market_data: Dict[str, Any]) -> str:
        """Get appropriate task instruction based on position status"""
        looking_for = market_data.get('looking_for', 'ENTRY')
        
        if looking_for == 'ENTRY':
            return """Analyze the market data and decide if this is a GOOD ENTRY POINT to BUY.
Consider:
- Is the trend favorable for entry?
- Are technical indicators aligned?
- Is risk-reward ratio acceptable?
- Is volatility suitable for new positions?

Respond with:
- BUY: If it's a good entry opportunity
- HOLD: If market conditions are unclear or unfavorable for entry"""
        else:  # EXIT
            return """Analyze if we should EXIT the current position (SELL).
Consider:
- Has the target been approached?
- Is momentum reversing?
- Are there signs of trend reversal?
- Should we take profit or cut loss?

Respond with:
- SELL: If it's time to exit the position
- HOLD: If we should continue holding the position"""
    
    def _get_allowed_actions(self, market_data: Dict[str, Any]) -> str:
        """Get allowed actions based on position status"""
        looking_for = market_data.get('looking_for', 'ENTRY')
        
        if looking_for == 'ENTRY':
            return "BUY|HOLD"
        else:  # EXIT
            return "SELL|HOLD"
    
    async def get_trading_signal(self, market_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Get trading signal from ChatGPT
        
        Args:
            market_data: Dictionary with market indicators
            
        Returns:
            Dictionary with trading decision:
            {
                "action": "BUY|SELL|HOLD",
                "confidence": float (0.0-1.0),
                "reason": str,
                "risk_level": "LOW|MEDIUM|HIGH"
            }
        """
        try:
            if not self.client:
                raise Exception("OpenAI client not initialized")
            
            # Build prompt
            prompt = self.build_prompt(market_data)
            
            # Call ChatGPT
            logger.info("Requesting trading signal from ChatGPT...")
            response = self.client.chat.completions.create(
                model=settings.openai_model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a quantitative trading expert. Always respond with valid JSON only."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=settings.openai_temperature,
                max_tokens=settings.openai_max_tokens,
                response_format={"type": "json_object"}  # Force JSON response
            )
            
            # Extract response
            content = response.choices[0].message.content
            logger.debug(f"ChatGPT raw response: {content}")
            
            # Parse JSON
            signal = json.loads(content)
            
            # Validate response
            self._validate_signal(signal)
            
            logger.info(
                f"AI Signal: {signal['action']} "
                f"(confidence: {signal['confidence']}, "
                f"risk: {signal['risk_level']})"
            )
            
            return signal
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse ChatGPT response as JSON: {e}")
            # Return safe default
            return self._generate_simulated_signal(market_data)
        except Exception as e:
            logger.error(f"Failed to get AI signal: {e}")
            # Generate simulated signal for testing
            logger.warning("Generating simulated AI signal for testing...")
            return self._generate_simulated_signal(market_data)
    
    def _generate_simulated_signal(self, market_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate a simulated trading signal based on technical indicators
        Used when OpenAI is not available
        
        Args:
            market_data: Market context data
            
        Returns:
            Simulated trading signal
        """
        import random
        
        looking_for = market_data.get('looking_for', 'ENTRY')
        
        # Analyze technical indicators
        rsi = market_data.get('rsi', 50)
        trend = market_data.get('trend', 'NEUTRAL')
        volatility = market_data.get('volatility', 1.5)
        
        if looking_for == 'ENTRY':
            # Looking for BUY opportunity
            # Simple rules-based logic
            buy_score = 0
            
            # RSI based scoring
            if rsi < 40:  # Oversold
                buy_score += 3
            elif rsi < 50:
                buy_score += 2
            elif rsi < 60:
                buy_score += 1
            
            # Trend based scoring
            if trend == 'BULLISH':
                buy_score += 3
            elif trend == 'NEUTRAL':
                buy_score += 1
            
            # Volatility based scoring (lower is better for entry)
            if volatility < 1.5:
                buy_score += 2
            elif volatility < 2.0:
                buy_score += 1
            
            # Decide action based on score
            if buy_score >= 6:
                action = "BUY"
                confidence = 0.60 + random.uniform(0, 0.20)
                risk_level = "LOW"
                reason = f"Simulated: Bullish indicators detected. RSI={rsi:.1f}, Trend={trend}"
            elif buy_score >= 4:
                action = "BUY"
                confidence = 0.50 + random.uniform(0, 0.15)
                risk_level = "MEDIUM"
                reason = f"Simulated: Moderate bullish signals. RSI={rsi:.1f}, Trend={trend}"
            else:
                action = "HOLD"
                confidence = 0.30 + random.uniform(0, 0.20)
                risk_level = "MEDIUM"
                reason = f"Simulated: Waiting for better entry. RSI={rsi:.1f}, Trend={trend}"
        
        else:  # EXIT
            # Looking for SELL opportunity
            sell_score = 0
            
            # RSI based scoring
            if rsi > 70:  # Overbought
                sell_score += 3
            elif rsi > 60:
                sell_score += 2
            
            # Trend based scoring
            if trend == 'BEARISH':
                sell_score += 3
            elif trend == 'NEUTRAL':
                sell_score += 1
            
            # Decide action based on score
            if sell_score >= 4:
                action = "SELL"
                confidence = 0.60 + random.uniform(0, 0.20)
                risk_level = "LOW"
                reason = f"Simulated: Exit signals detected. RSI={rsi:.1f}, Trend={trend}"
            else:
                action = "HOLD"
                confidence = 0.40 + random.uniform(0, 0.20)
                risk_level = "MEDIUM"
                reason = f"Simulated: Continue holding position. RSI={rsi:.1f}, Trend={trend}"
        
        return {
            "action": action,
            "confidence": round(confidence, 2),
            "reason": reason,
            "risk_level": risk_level
        }
    
    def _validate_signal(self, signal: Dict[str, Any]) -> None:
        """
        Validate AI signal structure and values
        
        Args:
            signal: Signal dictionary to validate
            
        Raises:
            ValueError: If signal is invalid
        """
        required_fields = ["action", "confidence", "reason", "risk_level"]
        
        # Check required fields
        for field in required_fields:
            if field not in signal:
                raise ValueError(f"Missing required field: {field}")
        
        # Validate action
        if signal["action"] not in ["BUY", "SELL", "HOLD"]:
            raise ValueError(f"Invalid action: {signal['action']}")
        
        # Validate confidence
        confidence = signal["confidence"]
        if not isinstance(confidence, (int, float)) or not (0.0 <= confidence <= 1.0):
            raise ValueError(f"Invalid confidence: {confidence}")
        
        # Validate risk level
        if signal["risk_level"] not in ["LOW", "MEDIUM", "HIGH"]:
            raise ValueError(f"Invalid risk_level: {signal['risk_level']}")
        
        # Validate reason
        if not isinstance(signal["reason"], str) or not signal["reason"]:
            raise ValueError("Reason must be a non-empty string")
    
    def validate_signal_against_rules(self, signal: Dict[str, Any]) -> bool:
        """
        Validate signal against configured rules
        
        Args:
            signal: AI signal to validate
            
        Returns:
            True if signal passes all rules, False otherwise
        """
        try:
            # Check confidence threshold
            if signal["confidence"] < settings.ai_confidence_threshold:
                logger.warning(
                    f"Signal confidence {signal['confidence']} below threshold "
                    f"{settings.ai_confidence_threshold}"
                )
                return False
            
            # Check risk level
            if signal["risk_level"] not in settings.acceptable_risk_levels_list:
                logger.warning(
                    f"Signal risk level {signal['risk_level']} not in acceptable levels "
                    f"{settings.acceptable_risk_levels_list}"
                )
                return False
            
            logger.info("Signal passed all validation rules")
            return True
            
        except Exception as e:
            logger.error(f"Failed to validate signal: {e}")
            return False


# Global AI engine instance
ai_engine = AIEngine()
