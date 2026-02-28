import requests
import json
import time
import os
from datetime import datetime, timezone
from pathlib import Path

# Subreddits to scrape
SUBREDDITS = [
    "AskReddit",
    "todayilearned",
    "pics",
    "funny",
    "worldnews",
    "science",
    "Showerthoughts",
    "explainlikeimfive",
    "LifeProTips",
    "movies",
    "gaming",
    "news",
    "aww",
    "mildlyinteresting",
    "unpopularopinion",
    "tifu",
]

# Scrape multiple combinations to maximize data
SORTS = ["top", "hot", "new"]
TIME_FILTERS = ["week", "month", "year", "all"]
MAX_POSTS_PER_COMBO = 1000
OUTPUT_DIR = "data/raw"

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) RedditScraper/1.0'
}
REQUEST_DELAY = 1.0


def extract_post_data(post):
    data = post['data']
    return {
        'id': data.get('id'),
        'name': data.get('name'),
        'subreddit': data.get('subreddit'),
        'title': data.get('title'),
        'selftext': data.get('selftext', ''),
        'score': data.get('score', 0), # make sure it non 0
        'upvote_ratio': data.get('upvote_ratio', 0.0), # make sure it non 0
        'num_comments': data.get('num_comments', 0), # make sure it non 0
        'created_utc': data.get('created_utc'),
        'author': data.get('author'),
        'is_self': data.get('is_self', False), # in preproc, check if all are False and if so, set to None
        'over_18': data.get('over_18', False), # in preproc, check if all are False and if so, set to None
        'stickied': data.get('stickied', False), # in preproc, check if all are False and if so, set to None
        'locked': data.get('locked', False), # in preproc, check if all are False and if so, set to None
        'link_flair_text': data.get('link_flair_text'),
        'url': data.get('url'),
        'permalink': data.get('permalink'),
        'domain': data.get('domain'),
        'scraped_at': datetime.now(timezone.utc).isoformat()
    }


def scrape_subreddit(subreddit, sort, time_filter, max_posts=MAX_POSTS_PER_COMBO):
    all_posts = []
    after = None
    
    while len(all_posts) < max_posts:
        url = f"https://www.reddit.com/r/{subreddit}/{sort}.json"
        params = {'limit': 100, 't': time_filter, 'raw_json': 1}
        if after:
            params['after'] = after
        
        try:
            response = requests.get(url, headers=HEADERS, params=params)
            response.raise_for_status()
            data = response.json()
            
            posts = data['data']['children']
            if not posts:
                break
            
            for post in posts:
                if len(all_posts) >= max_posts:
                    break
                all_posts.append(extract_post_data(post))
            
            after = data['data'].get('after')
            
            if not after:
                break
            
            time.sleep(REQUEST_DELAY)
            
        except requests.exceptions.RequestException as e:
            print(f"Error: {e}")
            time.sleep(5)
            continue
    
    return all_posts


def save_data(subreddit, posts, sort, time_filter):
    output_path = Path(OUTPUT_DIR)
    output_path.mkdir(parents=True, exist_ok=True)
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"{subreddit}_{sort}_{time_filter}_{timestamp}.json"
    filepath = output_path / filename
    
    with open(filepath, 'w') as f:
        json.dump({
            'subreddit': subreddit,
            'sort': sort,
            'time_filter': time_filter,
            'scraped_at': datetime.now(timezone.utc).isoformat(),
            'total_posts': len(posts),
            'posts': posts
        }, f, indent=2)
    
    return filepath


def scrape_all_for_subreddit(subreddit):
    all_posts = {}  # id -> post (deduplication)
    
    print(f"Scraping r/{subreddit}...")
    
    for sort in SORTS:
        time_filters = TIME_FILTERS if sort == "top" else ["all"]  # Only top uses time filter
        
        for time_filter in time_filters:
            print(f"  {sort}/{time_filter}...", end=" ")
            posts = scrape_subreddit(subreddit, sort, time_filter)
            
            new_count = 0
            for post in posts:
                if post['id'] not in all_posts:
                    all_posts[post['id']] = post
                    new_count += 1
            
            print(f"{len(posts)} fetched, {new_count} new (total: {len(all_posts)})")
            time.sleep(2)
    
    return list(all_posts.values())


def save_combined(subreddit, posts):
    output_path = Path(OUTPUT_DIR)
    output_path.mkdir(parents=True, exist_ok=True)
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"{subreddit}_combined_{timestamp}.json"
    filepath = output_path / filename
    
    with open(filepath, 'w') as f:
        json.dump({
            'subreddit': subreddit,
            'scraped_at': datetime.now(timezone.utc).isoformat(),
            'total_posts': len(posts),
            'posts': posts
        }, f, indent=2)
    
    print(f"Saved {len(posts)} unique posts to {filepath}")
    return filepath


def main():
    print(f"Scraping {len(SUBREDDITS)} subreddits")
    print(f"Sorts: {SORTS}, Time filters: {TIME_FILTERS}")
    print()
    
    total_posts = 0
    for subreddit in SUBREDDITS:
        posts = scrape_all_for_subreddit(subreddit)
        save_combined(subreddit, posts)
        total_posts += len(posts)
        print()
    
    print(f"Done! Total: {total_posts} unique posts across {len(SUBREDDITS)} subreddits")


if __name__ == '__main__':
    main()
