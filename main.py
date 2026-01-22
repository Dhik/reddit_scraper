from scraper import RedditScraper
from connect_db import Database
from urllib.parse import urlparse, unquote
from dotenv import load_dotenv
import logging
import sys
import json
import os

# Load environment variables from .env file
load_dotenv()

# Configure logging with formatted output
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)-8s | %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger(__name__)

def print_separator(title=""):
    if title:
        logger.info("=" * 60)
        logger.info(f"  {title}")
        logger.info("=" * 60)
    else:
        logger.info("-" * 60)

# Reddit credentials from environment variables
reddit_client_id = os.getenv('REDDIT_CLIENT_ID')
reddit_client_secret = os.getenv('REDDIT_CLIENT_SECRET')
reddit_user_agent = os.getenv('REDDIT_USER_AGENT')

# Database URL from environment variables
database_url = os.getenv('DATABASE_URL')
db_url = urlparse(database_url) if database_url else None

# Data file path
DATA_FILE = 'scraped_posts.json'

def scrape_reddit():
    """Phase 1: Scrape Reddit and save to JSON file (Run with VPN ON)"""
    print_separator("PHASE 1: SCRAPE REDDIT (VPN ON)")

    # Step 1: Initialize Reddit Scraper
    print_separator("STEP 1: Initializing Reddit Scraper")
    logger.info(f"Client ID: {reddit_client_id[:10]}...")
    logger.info(f"User Agent: {reddit_user_agent}")

    try:
        scraper = RedditScraper(
            client_id=reddit_client_id,
            client_secret=reddit_client_secret,
            user_agent=reddit_user_agent
        )
        logger.info("Reddit scraper initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize Reddit scraper: {e}")
        return

    # Step 2: Scrape subreddit
    print_separator("STEP 2: Scraping Subreddit")
    subreddit_name = 'backlinkseo'
    keyword = 'website indexing'
    logger.info(f"Subreddit: r/{subreddit_name}")
    logger.info(f"Keyword: '{keyword}'")
    logger.info("Connecting to Reddit API... (this may take a moment)")

    try:
        scraped_data = scraper.scrape_subreddit(subreddit_name, keyword)
        logger.info(f"Scraped {len(scraped_data)} posts")

        if scraped_data:
            logger.info("Sample of scraped data:")
            for i, post in enumerate(scraped_data[:3]):
                logger.info(f"  Post {i+1}: {post['title'][:50]}...")
        else:
            logger.warning("No posts were scraped!")
            return
    except Exception as e:
        logger.error(f"Failed to scrape subreddit: {e}")
        return

    # Step 3: Save to JSON file
    print_separator("STEP 3: Saving to JSON File")

    # Add subreddit_name to each post for later use
    for post in scraped_data:
        post['subreddit_name'] = subreddit_name

    try:
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(scraped_data, f, indent=2, ensure_ascii=False)
        logger.info(f"Saved {len(scraped_data)} posts to '{DATA_FILE}'")
    except Exception as e:
        logger.error(f"Failed to save to JSON: {e}")
        return

    print_separator("SCRAPE COMPLETED")
    logger.info(f"Total posts scraped: {len(scraped_data)}")
    logger.info("")
    logger.info(">>> Next step: Turn OFF VPN and run: python main.py upload")


def upload_to_database():
    """Phase 2: Upload JSON data to Supabase (Run with VPN OFF)"""
    print_separator("PHASE 2: UPLOAD TO SUPABASE (VPN OFF)")

    # Step 1: Load data from JSON
    print_separator("STEP 1: Loading Data from JSON")

    if not os.path.exists(DATA_FILE):
        logger.error(f"Data file '{DATA_FILE}' not found!")
        logger.error("Run 'python main.py scrape' first (with VPN ON)")
        return

    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            scraped_data = json.load(f)
        logger.info(f"Loaded {len(scraped_data)} posts from '{DATA_FILE}'")
    except Exception as e:
        logger.error(f"Failed to load JSON: {e}")
        return

    if not scraped_data:
        logger.warning("No data to upload!")
        return

    # Step 2: Connect to Database
    print_separator("STEP 2: Connecting to Supabase PostgreSQL")

    decoded_password = unquote(db_url.password) if db_url.password else ""

    logger.info(f"Host: {db_url.hostname}")
    logger.info(f"Port: {db_url.port}")
    logger.info(f"Database: {db_url.path[1:].split('?')[0]}")
    logger.info(f"User: {db_url.username}")
    logger.info(f"Password: {'*' * len(decoded_password)} (decoded)")

    try:
        db = Database()
        db.host = db_url.hostname
        db.user = db_url.username
        db.password = decoded_password
        db.database = db_url.path[1:].split('?')[0]

        logger.info("Attempting database connection...")
        db.connect_to_db()
        logger.info("Database connected successfully!")
    except Exception as e:
        logger.error(f"Failed to connect to database: {e}")
        return

    # Step 3: Create table
    print_separator("STEP 3: Creating Table (if not exists)")

    create_table_query = """
    CREATE TABLE IF NOT EXISTS reddit_posts (
            id SERIAL PRIMARY KEY,
            title TEXT,
            selftext TEXT,
            score INTEGER,
            url TEXT,
            upvotes INTEGER,
            created TIMESTAMP,
            suggested_answer TEXT,
            subreddit_name TEXT
        )
    """

    try:
        db.execute_query_no_values(create_table_query)
        db.db_commit()
        logger.info("Table 'reddit_posts' is ready")
    except Exception as e:
        logger.error(f"Failed to create table: {e}")
        return

    # Step 4: Insert data
    print_separator("STEP 4: Inserting Data")

    inserted_count = 0
    failed_count = 0

    for i, post in enumerate(scraped_data):
        insert_query = """
        INSERT INTO reddit_posts (title, selftext, score, url, upvotes, created, subreddit_name)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        values = (
            post['title'],
            post['selftext'],
            post['score'],
            post['url'],
            post['upvotes'],
            post['created'],
            post.get('subreddit_name', 'unknown')
        )

        try:
            db.execute_query_multiple_values(insert_query, values)
            inserted_count += 1
            logger.info(f"  [{i+1}/{len(scraped_data)}] Inserted: {post['title'][:40]}...")
        except Exception as e:
            failed_count += 1
            logger.error(f"  [{i+1}/{len(scraped_data)}] Failed: {e}")

    logger.info(f"Insertion complete: {inserted_count} succeeded, {failed_count} failed")

    # Step 5: Commit and disconnect
    print_separator("STEP 5: Finalizing")

    try:
        db.db_commit()
        logger.info("Changes committed to database")

        db.db_disconnect()
        logger.info("Database connection closed")
    except Exception as e:
        logger.error(f"Error during finalization: {e}")

    print_separator("UPLOAD COMPLETED")
    logger.info(f"Total posts uploaded: {inserted_count}")

    # Optionally delete the JSON file after successful upload
    # os.remove(DATA_FILE)
    # logger.info(f"Deleted '{DATA_FILE}'")


def show_help():
    print("""
Reddit Scraper - Two-Phase Operation
=====================================

Usage:
  python main.py scrape    Scrape Reddit posts (requires VPN ON)
  python main.py upload    Upload to Supabase (requires VPN OFF)
  python main.py help      Show this help message

Workflow:
  1. Turn ON your VPN
  2. Run: python main.py scrape
  3. Turn OFF your VPN
  4. Run: python main.py upload
""")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        show_help()
        sys.exit(1)

    command = sys.argv[1].lower()

    if command == 'scrape':
        scrape_reddit()
    elif command == 'upload':
        upload_to_database()
    elif command == 'help':
        show_help()
    else:
        logger.error(f"Unknown command: {command}")
        show_help()
        sys.exit(1)
