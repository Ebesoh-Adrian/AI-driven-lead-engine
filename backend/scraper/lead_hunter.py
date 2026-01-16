"""
Lead Hunter - Web scraping module for discovering leads.
"""
import asyncio
from playwright.async_api import async_playwright, Browser, Page
from supabase import create_client, Client
import os
from dotenv import load_dotenv
import re
from urllib.parse import urlparse
from typing import List, Dict, Optional
from loguru import logger

load_dotenv()


class LeadHunter:
    """Main scraper class for finding and enriching leads."""

    def __init__(self):
        self.supabase: Client = create_client(
            os.getenv("SUPABASE_URL"),
            os.getenv("SUPABASE_KEY")
        )
        self.headless = os.getenv("SCRAPER_HEADLESS", "True").lower() == "true"
        self.delay_ms = int(os.getenv("SCRAPER_DELAY_MS", "2000"))
        self.user_agent = os.getenv("SCRAPER_USER_AGENT")
        
        logger.info("LeadHunter initialized")

    async def scrape_google_maps(
        self, 
        query: str, 
        location: str, 
        max_results: int = 50
    ) -> List[Dict]:
        """
        Scrape businesses from Google Maps.
        
        Args:
            query: Search query (e.g., "marketing agencies")
            location: Location (e.g., "Lagos, Nigeria")
            max_results: Maximum number of results to scrape
            
        Returns:
            List of lead dictionaries
        """
        logger.info(f"Starting Google Maps scrape: '{query}' in '{location}'")
        
        async with async_playwright() as p:
            browser = await p.chromium.launch(
                headless=self.headless,
                args=['--disable-blink-features=AutomationControlled']
            )
            
            context = await browser.new_context(
                user_agent=self.user_agent,
                viewport={'width': 1920, 'height': 1080}
            )
            
            page = await context.new_page()
            
            try:
                # Navigate to Google Maps
                search_url = f"https://www.google.com/maps/search/{query.replace(' ', '+')}+in+{location.replace(' ', '+')}"
                await page.goto(search_url, wait_until="networkidle")
                await asyncio.sleep(3)
                
                leads = []
                seen_names = set()
                
                # Scroll to load more results
                results_container = page.locator('[role="feed"]')
                
                for scroll_attempt in range(max_results // 10):
                    await results_container.evaluate("el => el.scrollBy(0, 10000)")
                    await asyncio.sleep(2)
                    logger.info(f"Scrolling... attempt {scroll_attempt + 1}")
                
                # Get all business cards
                cards = await page.locator('div[role="article"]').all()
                logger.info(f"Found {len(cards)} business cards")
                
                for i, card in enumerate(cards[:max_results]):
                    try:
                        # Get business name
                        name_elem = card.locator('div.fontHeadlineSmall')
                        name = await name_elem.inner_text() if await name_elem.count() > 0 else None
                        
                        if not name or name in seen_names:
                            continue
                        
                        seen_names.add(name)
                        logger.info(f"Processing {i+1}/{min(len(cards), max_results)}: {name}")
                        
                        # Click to get details
                        await card.click()
                        await asyncio.sleep(self.delay_ms / 1000)
                        
                        # Extract website
                        website = None
                        try:
                            website_button = page.locator('a[data-item-id="authority"]')
                            if await website_button.count() > 0:
                                website = await website_button.get_attribute('href')
                        except Exception as e:
                            logger.debug(f"No website found for {name}: {e}")
                        
                        # Extract phone
                        phone = None
                        try:
                            phone_button = page.locator('button[data-item-id^="phone"]')
                            if await phone_button.count() > 0:
                                phone_data = await phone_button.get_attribute('data-item-id')
                                if phone_data:
                                    phone = phone_data.replace('phone:tel:', '')
                        except Exception as e:
                            logger.debug(f"No phone found for {name}: {e}")
                        
                        # Extract address
                        address = None
                        try:
                            address_button = page.locator('button[data-item-id="address"]')
                            if await address_button.count() > 0:
                                address = await address_button.inner_text()
                        except Exception as e:
                            logger.debug(f"No address found for {name}: {e}")
                        
                        lead_data = {
                            'company_name': name,
                            'website_url': website,
                            'contact_phone': phone,
                            'location': address or location,
                            'scrape_source': 'google_maps',
                            'website_content': None,
                        }
                        
                        # If website exists, scrape it for email and content
                        if website:
                            email, content = await self.scrape_website(website, browser)
                            lead_data['contact_email'] = email
                            lead_data['website_content'] = content
                        
                        # Save to database
                        try:
                            result = self.supabase.table('leads').upsert(
                                lead_data, 
                                on_conflict='website_url'
                            ).execute()
                            
                            if result.data:
                                leads.append(lead_data)
                                await self.log_activity('scrape_completed', name)
                                logger.success(f"✓ Saved: {name}")
                        except Exception as e:
                            logger.error(f"Failed to save {name}: {e}")
                        
                    except Exception as e:
                        logger.error(f"Error processing card: {e}")
                        continue
                
                logger.success(f"Scraping completed: {len(leads)} leads found")
                return leads
                
            finally:
                await browser.close()

    async def scrape_website(
        self, 
        url: str, 
        browser: Browser
    ) -> tuple[Optional[str], Optional[str]]:
        """
        Visit a website to extract email and content.
        
        Returns:
            (email, content) tuple
        """
        try:
            page = await browser.new_page()
            await page.goto(url, timeout=10000, wait_until="domcontentloaded")
            
            # Get page content
            content = await page.content()
            text_content = await page.locator('body').inner_text()
            
            # Extract emails using regex
            emails = re.findall(
                r'\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b', 
                content
            )
            
            # Filter out common non-personal emails
            blocked_keywords = [
                'noreply', 'no-reply', 'support', 'info', 'hello',
                'contact', 'admin', 'webmaster', 'sales', 'marketing',
                'example.com', 'test', 'spam'
            ]
            
            valid_emails = [
                e for e in emails 
                if not any(keyword in e.lower() for keyword in blocked_keywords)
            ]
            
            email = valid_emails[0] if valid_emails else None
            
            # Get first 500 characters of meaningful content
            content_preview = text_content[:500].strip() if text_content else None
            
            await page.close()
            
            logger.info(f"Scraped {url}: email={'✓' if email else '✗'}, content={'✓' if content_preview else '✗'}")
            return email, content_preview
            
        except Exception as e:
            logger.error(f"Failed to scrape {url}: {e}")
            return None, None

    async def scrape_linkedin_company(
        self, 
        company_url: str
    ) -> Optional[Dict]:
        """
        Scrape LinkedIn company page (requires authentication).
        Note: LinkedIn aggressively blocks scrapers. Use API if possible.
        """
        logger.warning("LinkedIn scraping requires authentication and is not recommended")
        # Implement if you have ProxyCurl API key or similar service
        return None

    async def validate_email(self, email: str) -> bool:
        """
        Validate email address (basic check + optional API verification).
        
        Args:
            email: Email address to validate
            
        Returns:
            True if valid, False otherwise
        """
        # Basic regex validation
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(pattern, email):
            return False
        
        # Optional: Use Hunter.io API for verification
        hunter_api_key = os.getenv("HUNTER_IO_API_KEY")
        if hunter_api_key:
            try:
                import httpx
                async with httpx.AsyncClient() as client:
                    response = await client.get(
                        f"https://api.hunter.io/v2/email-verifier",
                        params={"email": email, "api_key": hunter_api_key}
                    )
                    data = response.json()
                    return data.get("data", {}).get("status") == "valid"
            except Exception as e:
                logger.error(f"Email validation failed: {e}")
        
        return True  # Assume valid if no API available

    async def log_activity(self, action: str, details: str):
        """Log activity to Supabase."""
        try:
            self.supabase.table('agent_logs').insert({
                'action_type': action,
                'details': {'message': details}
            }).execute()
        except Exception as e:
            logger.error(f"Failed to log activity: {e}")


async def main():
    """Example usage of LeadHunter."""
    hunter = LeadHunter()
    
    # Example: Scrape marketing agencies in Lagos
    leads = await hunter.scrape_google_maps(
        query="marketing agencies",
        location="Lagos, Nigeria",
        max_results=20
    )
    
    logger.info(f"\n{'='*50}")
    logger.info(f"Scraping completed!")
    logger.info(f"Total leads found: {len(leads)}")
    logger.info(f"{'='*50}\n")
    
    # Display results
    for i, lead in enumerate(leads, 1):
        logger.info(f"{i}. {lead['company_name']}")
        logger.info(f"   Website: {lead['website_url']}")
        logger.info(f"   Email: {lead['contact_email']}")
        logger.info(f"   Phone: {lead['contact_phone']}")
        logger.info("")


if __name__ == "__main__":
    asyncio.run(main())
