# Twitter Profile Scraper

A **Python-based web scraper** designed to extract detailed information from a public **Twitter (now X)** profile.
It uses **Selenium** to automate browser interactions and can gather **profile details**, **tweets**, and **replies**, saving the data locally in both **CSV** and **JSON** formats.

---

## Features

### Profile Scraping

Extracts comprehensive profile information, including:

* Username
* Profile and Banner Images
* Bio
* Date Joined
* Followers and Following counts

### Tweet Extraction

Gathers a specified number of tweets from the user's timeline. For each tweet, it collects:

* Tweet URL and Text
* Emojis and Media (images/videos)
* Date and Time of Post
* Engagement analytics (Likes, Views, Replies)

### Reply Scraping

Fetches a specified number of replies for each extracted tweet.

### Dual-Format Output

Saves the collected data into both:

* `.json` — nested structured format
* `.csv` — flat tabular format for easy analysis

### Configurable

Easily set:

* Target username
* Number of tweets to scrape
* Number of replies per tweet
  via a simple configuration file.

---

## 📁 File Structure

```
twitter_scrapper/
│
├── data/
│   ├── narendramodi.csv
│   └── nasa.csv
│
├── scraper/
│   ├── login.py             # Handles the browser setup and login process
│   ├── profile.py           # Extracts profile information
│   ├── tweet_extractor.py   # Manages tweet and reply extraction logic
│   ├── media.py             # Handles image and video URL extraction
│   ├── utils.py             # Contains helper functions for data parsing
│   └── save_data.py         # Manages saving data to CSV and JSON files
│
├── config.py                # Configuration file to set scraper parameters
├── main.py                  # The main script to run the scraper
└── requirements.txt         # Lists all necessary Python packages
```

---

## Setup and Installation

### 1️⃣ Prerequisites

Ensure the following are installed:

* **Python 3.x**
* **Microsoft Edge browser**
* **msedgedriver** (matching your Edge version)
  Download from the [Microsoft Edge WebDriver page](https://developer.microsoft.com/en-us/microsoft-edge/tools/webdriver/)
  and make sure it’s added to your **system PATH**.

---

### 2️⃣ Clone the Repository

```bash
git clone https://github.com/phereiitg/twitter_scrapper
cd twitter_scrapper
```

---

### 3️⃣ Install Dependencies

```bash
pip install -r requirements.txt
```

---

## ⚙️ Configuration

Before running the scraper, edit the `config.py` file to set the scraping parameters:

```python
# config.py

# Set the username of the Twitter profile you want to scrape
username = "narendramodi"

# Set the number of tweets to extract from the profile
post_count = 3

# Set the maximum number of replies to scrape for each tweet
max_replies = 10

# These settings are for scrolling on the profile page to find tweets
scroll_pause = 2
scroll_count = int(post_count / 2)
```

---

## Usage

Once configured, run the scraper from your terminal:

```bash
python main.py
```

### The script will:

1. Open the Edge browser and navigate to the X login page.
2. Pause for 20 seconds to let you **manually log in** to an X account.
3. Once you press **Enter** in the terminal, it navigates to the target user's profile.
4. Scrape **profile information**, **tweets**, and **replies** as per your configuration.
5. Save the results inside the `data/` directory.

---

## Output

After successful scraping, two files will be generated in the `data/` folder:

| File Type             | Description                                                                   |
| --------------------- | ----------------------------------------------------------------------------- |
| **`{username}.json`** | Contains all scraped data in a nested structure (profile + tweets + replies). |
| **`{username}.csv`**  | Flattened tabular data for use in spreadsheets or data analysis tools.        |

---

## Dependencies

| Library      | Purpose                                            |
| ------------ | -------------------------------------------------- |
| **Selenium** | Automates the browser to scrape dynamic content.   |
| **yt-dlp**   | Extracts video URLs from media attached to tweets. |


---

## 💡 Author

Developed with ❤️ by **[Prakhar Gupta]**
🌐 GitHub: *[https://github.com/phereiitg]*
