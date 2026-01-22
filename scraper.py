import praw
from datetime import datetime
import json
import time

class BaseRedditScraper:
    def __init__(self):
        pass

    def scrape_subreddit(self, subreddit_name: str, keyword: str, time_filter: str = 'all', max_age_years: int = 2) -> list:
        """
        Scrape posts from a specified subreddit based on a keyword search.

        This method searches for posts in the given subreddit that match the specified keyword.
        It collects various data points for each post and returns them as a list of dictionaries.

        Args:
            subreddit_name (str): The name of the subreddit to scrape.
            keyword (str): The search term to use for finding relevant posts.
            time_filter (str, optional): Time filter for the search. Defaults to 'all'.
                                         Options: 'all', 'day', 'hour', 'month', 'week', 'year'
            max_age_years (int, optional): Maximum age of posts to include, in years. Defaults to 2.

        Returns:
            list: A list of dictionaries, where each dictionary contains data about a single post.

        """
        pass

    def save_to_json(self, data: list, filename: str) -> None:
        """
        Save the provided data to a JSON file.

        Args:
            data (list): The data to be saved to the JSON file.
            filename (str): The name of the file to save the data to.

        Returns:
            None
        """
        pass


class RedditScraper(BaseRedditScraper):
    def __init__(self, client_id: str, client_secret: str, user_agent: str):
        self.reddit = praw.Reddit(
            client_id=client_id,
            client_secret=client_secret,
            user_agent=user_agent
        )

    def scrape_subreddit(self, subreddit_name: str, keyword: str, time_filter: str = 'all', max_age_years: int = 2) -> list:
        """
        Scrape posts from a specified subreddit based on a keyword search.

        This method searches for posts in the given subreddit that match the specified keyword.
        It collects various data points for each post and returns them as a list of dictionaries.

        Args:
            subreddit_name (str): The name of the subreddit to scrape.
            keyword (str): The search term to use for finding relevant posts.
            time_filter (str, optional): Time filter for the search. Defaults to 'all'.
                                         Options: 'all', 'day', 'hour', 'month', 'week', 'year'
            max_age_years (int, optional): Maximum age of posts to include, in years. Defaults to 2.

        Returns:
            list: A list of dictionaries, where each dictionary contains data about a single post.
        """

        if not subreddit_name or not keyword:
            print("Invalid subreddit name or keyword.")
            return []

        if not self.reddit:
            print("Reddit connection failed.")
            return []

        subreddit = self.reddit.subreddit(subreddit_name)
        posts_data = []

        search_results = subreddit.search(keyword, sort='new', time_filter=time_filter)
        if not search_results:
            print(f"No posts found for keyword '{keyword}' in subreddit '{subreddit_name}'.")
            return []

        for post in search_results:
            time.sleep(2)
            post_datetime = datetime.utcfromtimestamp(post.created_utc)

            if (datetime.utcnow().year - post_datetime.year) <= max_age_years:
                posts_data.append({
                    "title": post.title,
                    "selftext": post.selftext,
                    "score": post.score,
                    "url": post.url,
                    "upvotes": post.ups,
                    "created": post_datetime.isoformat()
                })

        if posts_data:
            print(f"Successfully scraped {len(posts_data)} records.")
        else:
            print(f"No recent posts matching the keyword '{keyword}' found within the past {max_age_years} years.")
        
        return posts_data

    def save_to_json(self, data: list, filename: str = 'reddit_posts.json') -> None:
        """
        Save the provided data to a JSON file.

        Args:
            data (list): The data to be saved to the JSON file.
            filename (str, optional): The name of the file to save the data to. Defaults to 'reddit_posts.json'.

        Returns:
            None
        """
        if not data:
            print("No data to save.")
            return

        with open(filename, 'w') as json_file:
            json.dump(data, json_file, indent=4)
        print(f"Data written to '{filename}'")
