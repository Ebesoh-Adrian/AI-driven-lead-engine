"""
CLI tool for running the lead scraper.
"""
import asyncio
import argparse
from lead_hunter import LeadHunter
from loguru import logger


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description='Lead Hunter - Scrape leads from various sources'
    )
    
    parser.add_argument(
        'query',
        type=str,
        help='Search query (e.g., "marketing agencies", "software companies")'
    )
    
    parser.add_argument(
        'location',
        type=str,
        help='Location (e.g., "Lagos, Nigeria", "New York, USA")'
    )
    
    parser.add_argument(
        '--max-results',
        type=int,
        default=50,
        help='Maximum number of leads to scrape (default: 50)'
    )
    
    parser.add_argument(
        '--source',
        type=str,
        choices=['google_maps', 'linkedin', 'yelp'],
        default='google_maps',
        help='Source to scrape from (default: google_maps)'
    )
    
    parser.add_argument(
        '--headless',
        action='store_true',
        help='Run browser in headless mode (no GUI)'
    )
    
    return parser.parse_args()


async def main():
    """Main CLI entry point."""
    args = parse_args()
    
    logger.info("="*60)
    logger.info("Lead Hunter - Starting scrape")
    logger.info("="*60)
    logger.info(f"Query: {args.query}")
    logger.info(f"Location: {args.location}")
    logger.info(f"Max Results: {args.max_results}")
    logger.info(f"Source: {args.source}")
    logger.info("="*60)
    
    hunter = LeadHunter()
    
    # Run appropriate scraper
    if args.source == 'google_maps':
        leads = await hunter.scrape_google_maps(
            query=args.query,
            location=args.location,
            max_results=args.max_results
        )
    elif args.source == 'linkedin':
        logger.error("LinkedIn scraping not yet implemented")
        return
    elif args.source == 'yelp':
        logger.error("Yelp scraping not yet implemented")
        return
    
    # Summary
    logger.info("\n" + "="*60)
    logger.success(f"Scraping completed successfully!")
    logger.info("="*60)
    logger.info(f"Total leads scraped: {len(leads)}")
    logger.info(f"Leads with emails: {sum(1 for l in leads if l.get('contact_email'))}")
    logger.info(f"Leads with phones: {sum(1 for l in leads if l.get('contact_phone'))}")
    logger.info(f"Leads with websites: {sum(1 for l in leads if l.get('website_url'))}")
    logger.info("="*60)
    
    logger.info("\nNext steps:")
    logger.info("1. Visit your dashboard to review the leads")
    logger.info("2. Run AI analysis on qualified leads")
    logger.info("3. Send personalized outreach messages")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.warning("\nScraping interrupted by user")
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
