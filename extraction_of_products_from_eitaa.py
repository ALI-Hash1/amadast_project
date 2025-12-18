import json
import time
import sqlite3
import os

import redis
import g4f
import g4f.Provider as P
from selenium.webdriver import Chrome
from selenium.webdriver.common.by import By
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

import queing_and_saving

CATEGORY_NAME = "لباس بافتنی"


def get_keywords_from_ai(category):
    """
        Generates search keywords for a specific category using the G4F AI framework.

        Args:
            category (str): The target business category (e.g., "Clothing").

        Returns:
            list: A list of Persian search keywords, or an empty list if an error occurs.
    """

    print(f"--- در حال پرسیدن کلمات کلیدی برای: {category}---")

    prompt = f"""
    Give me a JSON array of 5 specific Persian search keywords to find '{category}' shop channels in social media (Eitaa).
    Return ONLY the list of strings in valid JSON format. Example: [\"کلمه یک\", \"کلمه دو\"]
    """

    try:
        response = g4f.ChatCompletion.create(
            model=g4f.models.gpt_4,
            provider=g4f.Provider.AnyProvider,
            messages=[{"role": "user", "content": prompt}],
        )

        raw_content = response.strip()
        if "```" in raw_content:
            if "```json" in raw_content:
                raw_content = raw_content.split("```json")[1].split("```")[0].strip()
            else:
                raw_content = raw_content.split("```")[1].split("```")[0].strip()

        keywords_list = json.loads(raw_content)
        return keywords_list

    except Exception as e:
        print(f"Error connection or receiving from G4F: {e}")
        return []


class EitaaAIValidator:
    """
        Provides validation services using AI to determine the relevance of channels and posts.
    """

    def __init__(self, target_category):
        """
            Initializes the validator with a target category.
        """
        self.target_category = target_category

    def _call_ai(self, prompt):
        """
        Internal helper method to handle AI completion requests.
        """
        try:
            response = g4f.ChatCompletion.create(
                model=g4f.models.gpt_4,
                provider=g4f.Provider.AnyProvider,
                messages=[{"role": "user", "content": prompt}],
            )
            return response.strip()
        except Exception as e:
            print(f"error in connection with AI: {e}")
            return "NO"

    def is_channel_relevant(self, channel_bio):
        """
            Analyzes a channel's biography to decide if it is related to the target category.
            Operates with high tolerance to avoid skipping potential candidates.
        """
        if not channel_bio or len(channel_bio.strip()) < 2:
            return False

        prompt = f"""
        Act as a flexible content classifier. 
        Target Category: "{self.target_category}"
        Channel Biography: "{channel_bio}"

        Task: 
        Determine if this channel could POSSIBLY be related to "{self.target_category}".

        Guidelines for your decision:
        1. Be VERY GENEROUS. If there is even a minor or indirect mention of keywords, products, or topics related to "{self.target_category}", accept it.
        2. Accept the channel even if it's not a direct shop (e.g., it could be a blog, a gallery, or a wholesaler).
        3. Only reject (False) if the biography is COMPLETELY unrelated (e.g., if the topic is Religious, News, or Politics and has zero mention of the target category).
        4. If you are unsure, default to "true".

        Output strictly in JSON:
        {{"relevant": true, "reason": "why it might be related"}} or {{"relevant": false, "reason": "why it is totally unrelated"}}
        """

        try:
            raw_text = self._call_ai(prompt)

            if "```" in raw_text:
                raw_text = raw_text.split("```")[1].replace("json", "").strip()

            result = json.loads(raw_text)

            if result.get("relevant"):
                print(f"channel was approved with leniency. reason: {result.get('reason')}")
                return True
            else:
                print(f"the channel was completely irrelevant. reason: {result.get('reason')}")
                return False

        except Exception as e:
            print(f"AI error, default approval was applied.")
            return True

    def is_post_relevant(self, post_text):
        """
            Performs a strict evaluation of a single post to identify if it is a relevant product advertisement.
        """
        if len(post_text) < 15:
            return False

        prompt = f"""
        Act as a strict product filter.
        Target Category: "{self.target_category}"
        Post Text: "{post_text}"

        Question: Is this specific post advertising/selling a product related to the Target Category?

        Rules:
        1. Ignore "Good morning", "Daily news", "Religious quotes".
        2. Ignore "Ads for other channels" (Tablighat).
        3. Only say YES if it describes a product (Price, Size, Material, or Product Name).

        Answer STRICTLY one word: YES or NO.
        """

        answer = self._call_ai(prompt)

        clean_answer = answer.strip().upper()

        if "YES" in clean_answer:
            return True
        return False


keywords = get_keywords_from_ai(CATEGORY_NAME)

print("\n Final Result (Keyword List):")
print(keywords)


def get_driver():
    """
    Initializes a headless Chrome driver suitable for Docker environments.
    """
    chrome_options = Options()
    chrome_options.add_argument('--headless')  # Necessary for Docker (no monitor)
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--window-size=1920,1080')

    # Automatically manages the correct ChromeDriver version
    service = Service(ChromeDriverManager().install())
    return webdriver.Chrome(service=service, options=chrome_options)

driver = get_driver()


def eitaa_login():
    driver.get("https://web.eitaa.com/")

    driver.implicitly_wait(10)

    input_box = driver.find_element(By.CSS_SELECTOR, ".input-field-phone .input-field-input")
    input_box.click()

    driver.implicitly_wait(10)

    input_box.send_keys("9932775742")

    driver.implicitly_wait(10)

    driver.find_element(By.CSS_SELECTOR, ".btn-color-primary .c-ripple").click()

    time.sleep(25)


eitaa_login()

search_box = driver.find_element(By.CSS_SELECTOR, "input.input-field-input.i18n.input-search-input")
search_box.click()

time.sleep(4)

driver.find_element(By.CSS_SELECTOR,
                    "#search-container > div:nth-child(1) > div:nth-child(1) > nav:nth-child(1) > div:nth-child(5) > div:nth-child(2)").click()

time.sleep(2)

validator = EitaaAIValidator(CATEGORY_NAME)

time.sleep(1)

for keyword in keywords:
    search_box.click()

    search_box.send_keys(keyword)

    time.sleep(4)

    for i in range(1, 20):
        try:
            driver.find_element(By.XPATH,
                                f"/html/body/div[2]/div[1]/div[1]/div/div/div[2]/div[2]/div[3]/div/div/div[5]/div/div/ul/li[{i}]").click()
        except Exception:
            break

        time.sleep(6)

        driver.find_element(By.XPATH,
                            "/html/body/div[2]/div[1]/div[2]/div/div/div[2]/div[1]/div/avatar-element/img").click()

        time.sleep(2)

        bio = driver.find_element(By.XPATH, "/html/body/div[2]/div[1]/div[3]/div/div/div[2]/div/div/div[2]").text

        check = validator.is_channel_relevant(bio)

        if check:

            print("this channel is relevant. continuing the extraction process...")

            date_posts = driver.find_elements(By.CSS_SELECTOR, "div.bubbles-date-group")

            counter = 0

            for day_post in date_posts:

                all_posts = day_post.find_elements(By.CSS_SELECTOR, "div.bubble.channel-post")

                for post in all_posts:
                    try:
                        message = post.find_element(By.CSS_SELECTOR, "div.message").text
                    except Exception:
                        message = "(بدون متن)"
                        continue
                    try:
                        attachment = post.find_element(By.CSS_SELECTOR, "div.attachment img").get_attribute("src")

                    except Exception:
                        attachment = None

                    if message:
                        if validator.is_post_relevant(message):
                            data = {"id": counter, "message": message, "image_url": attachment}
                            with open(f"json_files/posts{counter}.json", "at", encoding="utf-8") as f:
                                json.dump(data, f, ensure_ascii=False, indent=4)

                    counter += 1

        else:
            print("rejection from channel.")

    print('\n', "*" * 100)

    driver.find_element(By.CSS_SELECTOR, "i.tgico.btn-icon.tgico-close").click()

queing_and_saving.push_files_to_redis()
queing_and_saving.process_queue()
