import requests
from bs4 import BeautifulSoup
import time
import json
import hashlib
from telegram import Bot
from io import BytesIO
from PyPDF2 import PdfReader

TOKEN = "YOUR_BOT_TOKEN"
CHAT_ID = "YOUR_CHAT_ID"

BASE_URL = "https://jkssb.nic.in/"
bot = Bot(token=TOKEN)

# Load old data
try:
    with open("data.json", "r") as f:
        old_data = json.load(f)
except:
    old_data = {
        "whats_new": [],
        "selection_list": [],
        "advertisement": []
    }

def save_data():
    with open("data.json", "w") as f:
        json.dump(old_data, f)

def get_soup(url):
    r = requests.get(url)
    return BeautifulSoup(r.text, "html.parser")

# -------- WHAT'S NEW --------
def check_whats_new():
    soup = get_soup(BASE_URL)
    items = soup.find_all("a")

    new_items = []
    for i in items:
        text = i.get_text(strip=True)
        if "Notification" in text or "Advisory" in text:
            if text not in old_data["whats_new"]:
                new_items.append(text)
                old_data["whats_new"].append(text)

    for item in new_items:
        bot.send_message(CHAT_ID, f"🆕 What's New:\n{item}")

# -------- SELECTION LIST --------
def check_selection():
    soup = get_soup(BASE_URL)
    items = soup.find_all("a")

    new_items = []
    for i in items:
        text = i.get_text(strip=True)
        if "Selection" in text:
            if text not in old_data["selection_list"]:
                new_items.append(text)
                old_data["selection_list"].append(text)

    for item in new_items:
        bot.send_message(CHAT_ID, f"📋 Selection List:\n{item}")

# -------- ADVERTISEMENT (PDF TITLE) --------
def extract_pdf_title(pdf_url):
    try:
        r = requests.get(pdf_url)
        pdf = PdfReader(BytesIO(r.content))
        first_page = pdf.pages[0].extract_text()

        return first_page.split("\n")[0][:200]  # first line as subject
    except:
        return "New Advertisement Uploaded"

def check_advertisements():
    soup = get_soup(BASE_URL)
    links = soup.find_all("a")

    for link in links:
        href = link.get("href")
        text = link.get_text(strip=True)

        if href and ".pdf" in href and ("2025" in text or "2026" in text):
            full_link = BASE_URL + href if not href.startswith("http") else href

            if full_link not in old_data["advertisement"]:
                title = extract_pdf_title(full_link)

                bot.send_message(
                    CHAT_ID,
                    f"📢 Advertisement:\n{title}\n{full_link}"
                )

                old_data["advertisement"].append(full_link)

# -------- MAIN LOOP --------
while True:
    try:
        check_whats_new()
        check_selection()
        check_advertisements()

        save_data()
        time.sleep(120)

    except Exception as e:
        print("Error:", e)
        time.sleep(120)
