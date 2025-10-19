import yt_dlp
from yt_dlp import YoutubeDL
from selenium.webdriver.common.by import By

class QuietLogger:
    def debug(self, msg): 
        pass

    def warning(self, msg): 
        pass

    def error(self, msg): 
        pass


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