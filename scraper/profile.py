from selenium.webdriver.common.by import By

def extract_profile_info(driver, username):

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

    profile_info = {
    "username": username,
    "profile_image": img_url,
    "banner_image": bgi_url,
    "bio": bio_text,
    "joined": joined_text,
    "followers": followers_count,
    "following": following_count,
  }
    return profile_info
