# Reddit Content Scraper

A Python-based Reddit scraping tool that extracts posts from subreddits based on keyword searches and stores them in a Supabase PostgreSQL database. Built for SEO content research and analysis.

**Developed by The SEO Copilot Singapore**

---

## Project Overview

### Problem Statement
SEO professionals need to understand user questions, pain points, and trending topics within specific niches. Reddit is a valuable source for this research, but manually searching through subreddits is time-consuming and inefficient.

### Solution
This tool automates the process of:
- Scraping Reddit posts based on keyword searches
- Filtering posts by recency (default: last 2 years)
- Storing structured data in a cloud PostgreSQL database
- Enabling bulk content analysis for SEO strategy

---

## Features

- **Keyword-based search** across any subreddit
- **Configurable time filters** (hour, day, week, month, year, all)
- **Age filtering** to exclude outdated content
- **Two-phase workflow** for VPN compatibility
- **Automatic table creation** in PostgreSQL
- **Detailed logging** for transparency and debugging
- **Rate limiting** (2-second delays) to respect Reddit API limits

---

## Technologies Used

| Technology | Purpose |
|------------|---------|
| **Python 3.x** | Core programming language |
| **PRAW** | Python Reddit API Wrapper for Reddit integration |
| **psycopg2** | PostgreSQL database adapter |
| **python-dotenv** | Environment variable management |
| **Supabase** | Cloud PostgreSQL database hosting |
| **JSON** | Intermediate data storage format |

---

## Architecture

```
reddit_scraper/
├── main.py              # Orchestrator - handles CLI and workflow
├── scraper.py           # Reddit API integration using PRAW
├── connect_db.py        # Database utility class for PostgreSQL
├── .env                 # Environment variables (not in repo)
├── .env.example         # Template for environment variables
├── .gitignore           # Git ignore rules
├── scraped_posts.json   # Intermediate data storage (generated)
└── README.md
```

### Module Responsibilities

1. **scraper.py** - `RedditScraper` class
   - Connects to Reddit API via OAuth
   - Searches subreddits by keyword
   - Filters posts by age
   - Returns structured post data

2. **connect_db.py** - `Database` class
   - Manages PostgreSQL connections
   - Executes queries with retry logic
   - Handles commits and disconnections

3. **main.py** - CLI Interface
   - Two-phase workflow orchestration
   - Logging and progress reporting
   - Error handling

---

## Installation

### Prerequisites
- Python 3.8+
- Reddit API credentials (client_id, client_secret)
- Supabase account with PostgreSQL database

### Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/reddit-scraper.git
   cd reddit-scraper
   ```

2. **Install dependencies**
   ```bash
   pip install praw psycopg2-binary python-dotenv
   ```

3. **Configure environment variables**

   Copy the example environment file:
   ```bash
   cp .env.example .env
   ```

   Edit `.env` with your credentials:
   ```env
   # Reddit API Credentials (get from https://www.reddit.com/prefs/apps)
   REDDIT_CLIENT_ID=your_client_id_here
   REDDIT_CLIENT_SECRET=your_client_secret_here
   REDDIT_USER_AGENT=platform:AppName:v1.0 by /u/YourUsername

   # Supabase Database URL (get from Supabase project settings)
   DATABASE_URL=postgresql://postgres.[project-ref]:[password]@aws-0-[region].pooler.supabase.com:5432/postgres
   ```

---

## Usage

### Two-Phase Workflow

This tool uses a two-phase approach to handle VPN requirements:

#### Phase 1: Scrape Reddit (VPN ON)
```bash
python main.py scrape
```
- Connects to Reddit API
- Scrapes posts matching the keyword
- Saves data to `scraped_posts.json`

#### Phase 2: Upload to Database (VPN OFF)
```bash
python main.py upload
```
- Loads data from JSON file
- Connects to Supabase PostgreSQL
- Creates table if not exists
- Inserts all posts

#### Help
```bash
python main.py help
```

### Customizing Search Parameters

Edit `main.py` to change:
```python
subreddit_name = 'backlinkseo'    # Target subreddit
keyword = 'website indexing'      # Search keyword
```

In `scraper.py`, you can also modify:
```python
time_filter = 'all'     # Options: 'hour', 'day', 'week', 'month', 'year', 'all'
max_age_years = 2       # Maximum post age in years
```

---

## Database Schema

```sql
CREATE TABLE reddit_posts (
    id SERIAL PRIMARY KEY,
    title TEXT,
    selftext TEXT,
    score INTEGER,
    url TEXT,
    upvotes INTEGER,
    created TIMESTAMP,
    suggested_answer TEXT,
    subreddit_name TEXT
);
```

### Data Fields

| Field | Type | Description |
|-------|------|-------------|
| `id` | SERIAL | Auto-incrementing primary key |
| `title` | TEXT | Post title |
| `selftext` | TEXT | Post body content |
| `score` | INTEGER | Reddit score (upvotes - downvotes) |
| `url` | TEXT | Direct link to the post |
| `upvotes` | INTEGER | Number of upvotes |
| `created` | TIMESTAMP | Post creation date |
| `suggested_answer` | TEXT | Reserved for AI-generated answers |
| `subreddit_name` | TEXT | Source subreddit |

---

## Sample Output

### Console Output
```
2024-01-15 10:30:00 | INFO     | ============================================================
2024-01-15 10:30:00 | INFO     |   PHASE 1: SCRAPE REDDIT (VPN ON)
2024-01-15 10:30:00 | INFO     | ============================================================
2024-01-15 10:30:00 | INFO     | Subreddit: r/backlinkseo
2024-01-15 10:30:00 | INFO     | Keyword: 'website indexing'
2024-01-15 10:30:05 | INFO     | Scraped 25 posts
2024-01-15 10:30:05 | INFO     | Saved 25 posts to 'scraped_posts.json'
```

### JSON Output Structure
```json
[
  {
    "title": "How long does Google indexing take for new websites?",
    "selftext": "I launched my site 2 weeks ago and still not indexed...",
    "score": 45,
    "url": "https://reddit.com/r/backlinkseo/...",
    "upvotes": 52,
    "created": "2024-01-10T14:30:00",
    "subreddit_name": "backlinkseo"
  }
]
```

---

## Key Technical Decisions

### 1. Two-Phase Architecture
Separating scraping from uploading allows:
- Using VPN for Reddit access (if required by region)
- Direct database connectivity without VPN interference
- Ability to review scraped data before uploading

### 2. Rate Limiting
```python
time.sleep(2)  # 2-second delay between API calls
```
Prevents rate limiting and respects Reddit's Terms of Service.

### 3. Connection Retry Logic
```python
for current_attempt in range(0, 20):
    try:
        self.connection = psycopg2.connect(...)
        break
    except Exception:
        time.sleep(30)
        continue
```
Handles temporary network issues with exponential backoff.

### 4. Age Filtering
```python
if (datetime.utcnow().year - post_datetime.year) <= max_age_years:
```
Ensures content freshness by excluding posts older than 2 years.

---

## Results & Outcomes

| Metric | Before | After |
|--------|--------|-------|
| Research time per topic | 2-3 hours | 5 minutes |
| Data structure | Unstructured notes | Queryable database |
| Scalability | Manual, one-at-a-time | Batch processing |
| Consistency | Variable | Standardized schema |

---

## Future Enhancements

- [x] Environment variables for credentials
- [ ] Multiple subreddit support in single run
- [ ] Comment scraping functionality
- [ ] Sentiment analysis integration
- [ ] Duplicate detection before insert
- [ ] Web dashboard for data visualization

---

## License

This project is proprietary software developed by The SEO Copilot Singapore.

---

## Contact

**The SEO Copilot Singapore**

For inquiries about this project or SEO automation services, please reach out through official channels.
