from selenium import webdriver
from selenium.webdriver.edge.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import yt_dlp
import time
import re
import csv
import html
import json

class QuietLogger:
    def debug(self, msg):
        pass

    def warning(self, msg):
        pass

    def error(self, msg):
        pass

login_url = "https://x.com/login"

# USERNAME HERE !!!!!!!!!!!!!!
username = ""          
profile_url = f"https://x.com/{username}"
# csv_filename = f"{username}.csv"

options = Options()
options.add_argument("--start-maximized")
driver = webdriver.Edge(options=options)

driver.get(login_url)
print("Script holds 20 seconds to log in with a demo account.")
time.sleep(20)

input("if logged in, Press Enter to continue...")

driver.get(profile_url)
time.sleep(4)

post_count = 3
max_replies = 5
scroll_pause = 2
scroll_count = 3

all_tweets = {}

# Profile Image
try:
    img_element = driver.find_element(
        By.XPATH, '//div[@data-testid="primaryColumn"]//img[contains(@src, "profile_images")]')
    img_url = img_element.get_attribute('src')
except:
    img_url = "Not Found"

# Banner Image
try:
    bgi_element = driver.find_element(
        By.XPATH, '//img[contains(@src, "profile_banners")]')
    bgi_url = bgi_element.get_attribute('src')
except:
    bgi_url = "Not Found"

# Bio
try:
    bio_element = driver.find_element(
        By.XPATH, '//div[@data-testid="UserDescription"]')
    bio_text = bio_element.text.strip()
except:
    bio_text = "Not Found"

# Date Joined
try:
    joined_element = driver.find_element(
        By.XPATH,
        "//div[@data-testid='UserProfileHeader_Items']//span[contains(text(), 'Joined')]"
    )
    joined_text = joined_element.text.replace("Joined", "").strip()
except:
    joined_text = "Not Found"

# Followers
try:
    followers_elem = driver.find_element(
        By.XPATH, f"//a[contains(@href, '/{username}/verified_followers')]/span[1]")
    raw_text = followers_elem.text.strip().upper()

    if 'K' in raw_text:
        followers_count = int(float(raw_text.replace('K', '')) * 1_000)
    elif 'M' in raw_text:
        followers_count = int(float(raw_text.replace('M', '')) * 1_000_000)
    else:
        followers_count = int(raw_text.replace(',', ''))
except:
    followers_count = "Not Found"

# Following
try:
    following_elem = driver.find_element(
        By.XPATH, f"//a[contains(@href, '/{username}/following')]/span[1]")
    raw_text_f = following_elem.text.strip().upper()
    if 'K' in raw_text_f:
        following_count = int(float(raw_text_f.replace('K', '')) * 1_000)
    elif 'M' in raw_text_f:
        following_count = int(float(raw_text_f.replace('M', '')) * 1_000_000)
    else:
        following_count = int(raw_text_f.replace(',', ''))
except:
    following_count = "Not Found"



tweet_links = set()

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


tweet_links.update(extract_visible_tweet_links(driver, username))

for i in range(scroll_count):
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
    time.sleep(scroll_pause)
    tweet_links.update(extract_visible_tweet_links(driver, username))
    print(f"Scroll {i+1}/{scroll_count}")

print(f"Number of Tweets found: {len(tweet_links)}")

profile_info = {
    "username": username,
    "profile_image": img_url,
    "banner_image": bgi_url,
    "bio": bio_text,
    "joined": joined_text,
    "followers": followers_count,
    "following": following_count,
}

def block_text(block):
    text = "Not Found"
    try:
        elem_text = block.find_element(By.XPATH, './/div[@data-testid="tweetText"]')
        text =  elem_text.text
    except:
        text = "Not Found"
    return text

def block_emoji(block):
    try:
        elem_emoji = block.find_elements(By.XPATH, './/img[@alt]')
        emojis = [html.unescape(e.get_attribute('alt'))for e in elem_emoji]
    except:
        emojis = []
    tweet_emojis = ''.join(emojis).replace(
        "Image", "").strip() if emojis else "No Emojis"
    return tweet_emojis

def block_media_set(block, driver):
    media_urls = set()
    # Extract image media
    img_elements = block.find_elements(By.TAG_NAME, 'img')
    for img in img_elements:
        src = img.get_attribute("src")
        if src and "pbs.twimg.com/media" in src:
            media_urls.add(src)

    # Extract video using yt_dlp
    try:
        ydl_opts = {
            'quiet': True,
            'skip_download': True,
            'logger': QuietLogger()
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(driver.current_url, download=False)
            formats = info.get('formats', [])
            for f in formats:
                url = f.get('url')
                if url and '.m3u8' not in url:
                    media_urls.add(url)
    except:
        pass

    if not media_urls:
        media_urls.add("Not Found")
    
    return list(media_urls)

def block_media(block, driver):
    media_url = "Not Found"
    try:
        img_elements = block.find_elements(By.TAG_NAME, 'img')
        for img in img_elements:
            src = img.get_attribute("src")
            if src and "pbs.twimg.com/media" in src:
                media_url = src
    except:
        try:
           ydl_opts = {
               'quiet': True,
               'skip_download': True,
               'logger': QuietLogger()
           }   
           with yt_dlp.YoutubeDL(ydl_opts) as ydl:
               info = ydl.extract_info(driver.current_url, download=False)
               formats = info.get('formats', [])
               for f in formats:
                   url = f.get('url')
                   if url and '.m3u8' not in url:
                       media_url = url
        except:
            media_url = "Not Found"
    return media_url

def block_date(block):
    date = "Not Found"
    try:
       time_elem = block.find_element(By.TAG_NAME, 'time')
       datetime_val = time_elem.get_attribute("datetime")
       visible_time = time_elem.text
       date = f"{datetime_val} | {visible_time}"
    except:
        date = "Not Found"
    return date

def reply_date(block):
    date = "Not Found"
    try:
        time_elem = block.find_element(By.TAG_NAME, 'time')
        datetime_val = time_elem.get_attribute("datetime")
        date = datetime_val
    except:
        date = "Not Found"
    return date

def extract_analytics(block):
    try:
        engagement_div = block.find_element(By.XPATH, './/div[@role="group"][@aria-label]')
        aria_label = engagement_div.get_attribute("aria-label")

        analytics = {
            'replies': 0,
            'reposts': 0,
            'likes': 0,
            'bookmarks': 0,
            'views': 0
        }

        # Using regex to extract each number and type
        matches = re.findall(
            r'(\d[\d,]*)\s(replies|reposts|likes|bookmarks|views)', aria_label)
        for count, metric in matches:
            analytics[metric] = int(count.replace(',', ''))

        return analytics

    except Exception as e:
        print("Failed to extract analytics:", e)

def call_block(block):
    handle_elem = block.find_element(By.XPATH, './/span[contains(text(), "@")]')
    handle_text = handle_elem.text.strip().lower()
    handle = handle_text.replace('@', '')
    handle = handle.strip()
    return handle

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
        "reply_media": block_media_set(block, driver),
        "reply_analytics": extract_analytics(block)
    }
    return reply


i=1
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

all_data = {
    "profile": profile_info,
    "tweets": all_tweets
}

with open(f"{username}.json", "w", encoding="utf-8") as f:
    json.dump(all_data, f, ensure_ascii=False, indent=2)



def save_to_csv(data, username):
    profile = data["profile"]
    tweets = data["tweets"]

    with open(f"{username}.csv", "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)

        # Part 1: Profile Info
        writer.writerow(["Username", profile["username"]])
        writer.writerow(["Profile Image", profile["profile_image"]])
        writer.writerow(["Banner Image", profile["banner_image"]])
        writer.writerow(["Bio", profile["bio"]])
        writer.writerow(["Date Joined", profile["joined"]])
        writer.writerow(["Followers", profile["followers"]])
        writer.writerow(["Following", profile["following"]])
        writer.writerow([])  # Blank row after profile

        # Part 2: Headers
        writer.writerow([
            "tweet_number", "tweet_url", "tweet_text", "tweet_emoji", "tweet_media",
            "tweet_date", "tweet_likes", "tweet_views", "tweet_replies",
            "replier_username", "reply_text", "reply_emoji", "reply_date",
            "reply_media", "reply_likes", "reply_views"
        ])

    tweet_index = 1
    for key, tweet_block in tweets.items():
        main = tweet_block["main"]
        replies = tweet_block["replies"]

        tweet_url = main["tweet_url"]
        tweet_text = main["tweet_text"]
        tweet_emoji = main["tweet_emoji"]
        media_urls = main["tweet_media"] if isinstance(main["tweet_media"], list) else [main["tweet_media"]]
        tweet_date = main["tweet_date"]
        analytics = main.get("tweet_analytics", {})
        tweet_likes = analytics.get("likes", 0)
        tweet_views = analytics.get("views", 0)
        tweet_replies = analytics.get("replies", 0)

        # First row: tweet info + first reply (if any)
        first_reply = replies[0] if replies else None

        writer.writerow([
            tweet_index, tweet_url, tweet_text, tweet_emoji, media_urls[0] if media_urls else "",
            tweet_date, tweet_likes, tweet_views, tweet_replies,
            first_reply["handle"] if first_reply else "",
            first_reply["reply_text"] if first_reply else "",
            first_reply["reply_emoji"] if first_reply else "",
            first_reply["reply_date"] if first_reply else "",
            ", ".join(first_reply["reply_media"]) if first_reply else "",
            first_reply["reply_analytics"].get("likes", 0) if first_reply else "",
            first_reply["reply_analytics"].get("views", 0) if first_reply else ""
        ])

        # Remaining tweet media in separate rows (starting from index 1)
        for media_url in media_urls[1:]:
            writer.writerow(["", "", "", "", media_url])

        # Remaining replies
        for reply in replies[1:]:
            writer.writerow([
                "", "", "", "", "", "", "", "", "",
                reply["handle"],
                reply["reply_text"],
                reply["reply_emoji"],
                reply["reply_date"],
                ", ".join(reply["reply_media"]),
                reply["reply_analytics"].get("likes", 0),
                reply["reply_analytics"].get("views", 0)
            ])

        writer.writerow([])  # Blank row after each tweet
        tweet_index += 1

save_to_csv(all_data, username)
print("done")