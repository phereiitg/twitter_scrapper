import time
import re
from selenium.webdriver.common.by import By
from scraper.media import block_media_set
from scraper.utils import block_text, block_emoji, block_date, reply_date, call_block, extract_analytics
from config import scroll_pause, scroll_count

def extract_visible_tweet_links(driver, username):
    new_links = set()
    tweet_elements = driver.find_elements(
        By.XPATH, '//article[@data-testid="tweet"]')
    for article in tweet_elements:
        try:
            link_element = article.find_element(
                By.XPATH, './/a[contains(@href, "/status/")]')
            href = link_element.get_attribute('href')
            match = re.search(r'(https://x\.com/[^/]+/status/\d+)', href)
            if match:
                tweet_url = match.group(1)
                # Only include original tweets by user
                if f"https://x.com/{username}/status/" in tweet_url:
                    new_links.add(tweet_url)
        except:
            continue
    return new_links

def call_main(block, driver, tweet):
    found_main = True
    main = {
        "tweet_url": tweet,
        "tweet_text": block_text(block),
        "tweet_emoji": block_emoji(block),
        "tweet_media": block_media_set(block, driver),
        "tweet_date": block_date(block),
        "tweet_analytics": extract_analytics(block)
    }
    return main

def call_reply(block, driver, handle):
    reply = {
        "handle": handle,
        "reply_text": block_text(block),
        "reply_emoji": block_emoji(block),
        "reply_date": reply_date(block),
        # do block_media if you only want one media
        "reply_media": block_media_set(block, driver),
        "reply_analytics": extract_analytics(block)
    }
    return reply

def extract_tweets(driver, username, post_count, max_replies):
    tweet_links = set()
    tweet_links.update(extract_visible_tweet_links(driver, username))
    for i in range(scroll_count):
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(scroll_pause)
        tweet_links.update(extract_visible_tweet_links(driver, username))
        print(f"Scroll {i+1}/{scroll_count}")
    print(f"Number of Tweets found: {len(tweet_links)}")
    i=1
    all_tweets = {}
    for tweet in tweet_links:
        print(f"Processing tweet: {i} / {post_count}")
        driver.get(tweet)
        time.sleep(3)
        main_tweet_url = tweet
        try:
            length_blocks = 0
            seen_replies = set()
            scroll_attempts = 0
            stale_scrolls = 0
            main = {}
            replies = []

            while length_blocks <= (max_replies + 1) and stale_scrolls < 5:
                tweet_blocks = driver.find_elements(
                    By.XPATH, '//article[@data-testid="tweet"]')
                new_replies_found = 0

                for block in tweet_blocks:
                    try:
                        a_tag = block.find_element(By.XPATH, ".//a[contains(@href, '/status/')]")
                        href = a_tag.get_attribute("href")
                        match = re.search(r'(https://x\.com/[^/]+/status/\d+)', href)

                    except:
                        href = None
                        match = None

                    if not href:
                        continue

                    if match and href not in seen_replies:
                        href = match.group(1)
                        seen_replies.add(href)
                        handle = call_block(block)

                        if handle == username:
                            main = call_main(block, driver, tweet)
                        else:
                            reply = call_reply(block, driver, handle)
                            replies.append(reply)
                        
                        length_blocks += 1
                        new_replies_found += 1

                if new_replies_found == 0:
                    stale_scrolls += 1
                else:
                    stale_scrolls = 0

                driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(2)
                scroll_attempts += 1
            
            tweet_key = f"tweet_{i}"
            tweet_data = {
                "main": main,
                "replies": replies
            }
            all_tweets[tweet_key] = tweet_data

        except Exception as e:
            print(f"Error occurred: {e}")

        i += 1
        if i > post_count:
            break

    return all_tweets