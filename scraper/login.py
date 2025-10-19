import time
from selenium import webdriver
from selenium.webdriver.edge.options import Options

def login_to_x(username):
    login_url = "https://x.com/login"
    profile_url = f"https://x.com/{username}"

    # These are the options to set up edge driver
    # You can change the options as per your requirements
    
    options = Options()
    options.add_argument("--start-maximized")
    driver = webdriver.Edge(options=options)
    
    driver.get(login_url)
    print("Script holds 20 seconds to log in with a demo account.")
    time.sleep(20)
    input("If logged in, press Enter to continue...")
    driver.get(profile_url)
    print("Extracting Profile Information...")
    time.sleep(5)  # Wait for the profile page to load
    return driver