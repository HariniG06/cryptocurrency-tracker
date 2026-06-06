from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import pandas as pd
import os

# Chrome options
options = webdriver.ChromeOptions()
options.add_argument("--headless=new")

# Launch browser
driver = webdriver.Chrome(
    service=Service(ChromeDriverManager().install()),
    options=options
)

try:
    driver.get("https://coinmarketcap.com/")

    # Wait until table loads
    WebDriverWait(driver, 15).until(
        EC.presence_of_element_located((By.XPATH, "//table"))
    )

    rows = driver.find_elements(By.XPATH, "//table//tbody/tr")

    data = []
    rank = 1

    for row in rows:
        try:
            name = row.find_element(By.XPATH, ".//td[3]//p").text

            if "Index" in name:
                continue

            price = row.find_element(By.XPATH, ".//td[4]").text
            change_24h = row.find_element(By.XPATH, ".//td[5]").text
            market_cap = row.find_element(By.XPATH, ".//td[8]").text

            data.append([
                rank,
                name,
                price,
                change_24h,
                market_cap
            ])

            rank += 1

            if rank > 10:
                break

        except Exception as e:
            print(f"Row skipped: {e}")
            continue

    if len(data) == 0:
        print("No data scraped!")
        driver.quit()
        exit()

    df = pd.DataFrame(
        data,
        columns=["Rank", "Coin Name", "Price", "24h Change", "Market Cap"]
    )

    file_name = "crypto_prices.csv"

    if os.path.exists(file_name):
        try:
            os.remove(file_name)
        except PermissionError:
            print("Close the CSV file and run again!")
            driver.quit()
            exit()

    df.to_csv(file_name, index=False)

    print("CSV file updated successfully!")
    print(df)

finally:
    driver.quit()
