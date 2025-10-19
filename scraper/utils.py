import html
import re
from selenium.webdriver.common.by import By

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

def call_block(block):
    handle_elem = block.find_element(By.XPATH, './/span[contains(text(), "@")]')
    handle_text = handle_elem.text.strip().lower()
    handle = handle_text.replace('@', '')
    handle = handle.strip()
    return handle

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