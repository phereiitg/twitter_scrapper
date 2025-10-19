import csv 
import json

def save_to_json(data, username):
    with open(f"data/{username}.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def save_to_csv(data, username):
    profile = data["profile"]
    tweets = data["tweets"]

    with open(f"data/{username}.csv", "w", encoding="utf-8-sig", newline="") as f:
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