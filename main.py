from scraper.login import login_to_x
from scraper.profile import extract_profile_info
from scraper.tweet_extractor import extract_tweets
from scraper.save_data import save_to_csv
from scraper.save_data import save_to_json
from config import username, post_count, max_replies

if __name__ == "__main__":
    driver = login_to_x(username)
    profile_info = extract_profile_info(driver, username)
    tweets_data = extract_tweets(driver, username, post_count, max_replies)

    all_data = {
        "profile": profile_info,
        "tweets": tweets_data
    }

    # both the options to save data
    save_to_csv(all_data, username)
    save_to_json(all_data, username)
    print("Extraction done successfully!")
