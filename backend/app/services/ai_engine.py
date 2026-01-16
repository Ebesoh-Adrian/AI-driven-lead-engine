"""
AI Engine for lead analysis and message generation using Google Gemini.
"""
import google.generativeai as genai
from app.core.config import settings
from app.core.logging import logger
from app.models.schemas import AIAnalysisRequest, AIAnalysisResponse
import json
import re


class AIEngine:
    """AI-powered lead analysis and message generation."""

    def __init__(self):
        genai.configure(api_key=settings.GEMINI_API_KEY)
        self.model = genai.GenerativeModel(settings.GEMINI_MODEL)
        logger.info(f"AI Engine initialized with model: {settings.GEMINI_MODEL}")

    async def analyze_lead(self, request: AIAnalysisRequest) -> AIAnalysisResponse:
        """
        Analyze a lead and determine if they're qualified.
        Returns a score (0-100) and qualification status.
        """
        prompt = f"""
You are a B2B lead qualification expert. Analyze this business and determine if they would be a good fit for outreach.

Company: {request.company_name}
Website: {request.website_url}
Industry: {request.industry or 'Unknown'}
Website Content (first 500 chars): {request.website_content[:500] if request.website_content else 'No content available'}

Evaluation Criteria:
1. Do they appear to be a legitimate business? (check for professional website, clear offerings)
2. Are they in a B2B industry? (avoid B2C retail, restaurants unless specified)
3. Do they have decision-making budget? (size indicators, service offerings)
4. Is their contact information findable? (professional domain, not generic gmail)

Respond ONLY with valid JSON (no markdown, no explanation):
{{
    "score": 0-100,
    "is_qualified": true/false,
    "reason": "Brief 1-sentence explanation of the score"
}}

Score Guidelines:
- 80-100: Perfect fit (professional services, tech companies, agencies)
- 60-79: Good fit (medium businesses, clear B2B focus)
- 40-59: Maybe (small business, unclear offering)
- 0-39: Poor fit (B2C retail, no web presence, sketchy)
"""

        try:
            response = self.model.generate_content(
                prompt,
                generation_config={
                    "temperature": settings.AI_TEMPERATURE,
                    "max_output_tokens": settings.AI_MAX_TOKENS,
                }
            )

            # Extract JSON from response
            response_text = response.text.strip()
            
            # Remove markdown code blocks if present
            response_text = re.sub(r'```json\n?|\n?```', '', response_text)
            
            analysis = json.loads(response_text)

            logger.info(
                f"Lead analyzed: {request.company_name} - Score: {analysis['score']}"
            )

            return AIAnalysisResponse(
                score=analysis["score"],
                is_qualified=analysis["is_qualified"],
                reason=analysis["reason"],
            )

        except Exception as e:
            logger.error(f"AI analysis failed: {e}")
            # Return conservative default
            return AIAnalysisResponse(
                score=50,
                is_qualified=False,
                reason=f"Analysis failed: {str(e)}",
            )

    async def generate_personalized_message(
        self, company_name: str, website_url: str, website_content: str, channel: str = "email"
    ) -> str:
        """
        Generate a personalized outreach message.
        
        Args:
            company_name: Name of the company
            website_url: Company website
            website_content: Scraped content from website
            channel: 'email' or 'whatsapp'
        """
        
        if channel == "whatsapp":
            prompt = f"""
Write a brief, friendly WhatsApp message to {company_name}.

Context:
- Their website: {website_url}
- What they do: {website_content[:300]}

Requirements:
- Maximum 50 words
- Conversational and warm
- Mention something specific from their website
- Clear value proposition
- End with a simple question

Do NOT include:
- Subject lines
- Formal salutations
- Multiple paragraphs
"""
        else:  # email
            prompt = f"""
Write a professional cold email to {company_name}.

Context:
- Their website: {website_url}
- What they do: {website_content[:500]}

Requirements:
- Subject line (under 10 words)
- Body under 100 words
- Personalized hook (mention something specific from their site)
- Clear value proposition
- Single call-to-action (book a 15-min call)
- Friendly but professional tone

Format:
Subject: [your subject line]

[email body]

Do NOT include:
- Sender signature (we'll add that)
- Company name in greeting (use "Hi there" or "Hello team")
"""

        try:
            response = self.model.generate_content(
                prompt,
                generation_config={
                    "temperature": 0.8,  # More creative for messages
                    "max_output_tokens": 300,
                }
            )

            message = response.text.strip()
            logger.info(f"Message generated for {company_name}")
            return message

        except Exception as e:
            logger.error(f"Message generation failed: {e}")
            # Return a safe fallback
            if channel == "whatsapp":
                return f"Hi! I came across {company_name} and was impressed by your work. Would love to chat about how we could help you grow. Are you free for a quick call this week?"
            else:
                return f"Subject: Quick Question for {company_name}\n\nHi,\n\nI was browsing {website_url} and was impressed by what you're building. I think there might be a great opportunity for us to work together.\n\nWould you be open to a 15-minute call this week to explore?\n\nBest regards"

    async def analyze_sentiment(self, message_body: str) -> str:
        """
        Analyze sentiment of an incoming message.
        Returns: 'positive', 'neutral', 'negative', or 'hostile'
        """
        prompt = f"""
Analyze the sentiment of this reply to a cold outreach message.

Message: "{message_body}"

Classify as ONE of these (respond with just the word):
- positive: Interested, asks questions, wants to schedule
- neutral: Polite acknowledgment, needs more info, maybe later
- negative: Not interested, no thanks, wrong timing
- hostile: Angry, rude, threatens legal action, demands removal

Respond with ONLY ONE WORD from the above options.
"""

        try:
            response = self.model.generate_content(prompt)
            sentiment = response.text.strip().lower()

            # Validate response
            valid_sentiments = ["positive", "neutral", "negative", "hostile"]
            if sentiment not in valid_sentiments:
                sentiment = "neutral"

            logger.info(f"Sentiment analyzed: {sentiment}")
            return sentiment

        except Exception as e:
            logger.error(f"Sentiment analysis failed: {e}")
            return "neutral"

    async def should_respond(self, message_body: str, conversation_history: list) -> dict:
        """
        Determine if the AI should auto-respond or if human intervention is needed.
        
        Returns:
            {
                "should_respond": bool,
                "confidence": float,
                "suggested_response": str or None,
                "reason": str
            }
        """
        history_text = "\n".join(
            [f"{'Them' if msg['direction'] == 'inbound' else 'Us'}: {msg['body']}" 
             for msg in conversation_history[-3:]]  # Last 3 messages
        )

        prompt = f"""
Context: This is an ongoing sales conversation.

Conversation History:
{history_text}

New Message: "{message_body}"

Can this be safely auto-responded to, or does it need human review?

Auto-respond IF:
- Simple scheduling question ("When are you free?")
- Asking for basic info about pricing/process
- Confirmation message ("Yes, let's talk")

Needs Human IF:
- Specific technical questions
- Negotiation or pricing discussion
- Complaint or concern
- Ambiguous intent

Respond in JSON:
{{
    "should_respond": true/false,
    "confidence": 0.0-1.0,
    "suggested_response": "brief response if should_respond is true" or null,
    "reason": "brief explanation"
}}
"""

        try:
            response = self.model.generate_content(prompt)
            response_text = re.sub(r'```json\n?|\n?```', '', response.text.strip())
            decision = json.loads(response_text)
            
            logger.info(
                f"Response decision: {decision['should_respond']} (confidence: {decision['confidence']})"
            )
            return decision

        except Exception as e:
            logger.error(f"Response decision failed: {e}")
            # Safe default: always require human review on error
            return {
                "should_respond": False,
                "confidence": 0.0,
                "suggested_response": None,
                "reason": f"Error in analysis: {str(e)}"
            }


# Global AI engine instance
ai_engine = AIEngine()
