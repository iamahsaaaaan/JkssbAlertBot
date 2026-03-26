import requests
from bs4 import BeautifulSoup
import time
import json
import os
from telegram import Bot
from io import BytesIO
from PyPDF2 import PdfReader

TOKEN = os.getenv("TOKEN")
CHAT_ID = os.getenv("CHAT_ID")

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

def get_soup():
    r = requests.get(BASE_URL)
    return BeautifulSoup(r.text, "html.parser")

# -------- FORMAT MESSAGE --------
def send_message(title, text, link=None):
    msg = f"🔔 *{title}*\n\n{text}"
    if link:
        msg += f"\n\n🔗 {link}"

    bot.send_message(chat_id=CHAT_ID, text=msg, parse_mode="Markdown")

# -------- SEND PDF --------
def send_pdf(pdf_url, caption):
    try:
        file = requests.get(pdf_url)
        bot.send_document(
            chat_id=CHAT_ID,
            document=file.content,
            filename="document.pdf",
            caption=caption
        )
    except:
        send_message("PDF Upload Failed", pdf_url)

# -------- EXTRACT PDF TITLE --------
def extract_pdf_title(pdf_url):
    try:
        r = requests.get(pdf_url)
        pdf = PdfReader(BytesIO(r.content))
        text = pdf.pages[0].extract_text()

        if text:
            return text.split("\n")[0][:200]
    except:
        pass

    return "New Advertisement"

# -------- WHAT'S NEW --------
def check_whats_new():
    soup = get_soup()
    for a in soup.find_all("a"):
        text = a.get_text(strip=True)

        if "Notification" in text or "Advisory" in text:
            if text not in old_data["whats_new"]:
                old_data["whats_new"].append(text)

                send_message("What's New", text)

# -------- SELECTION LIST --------
def check_selection():
    soup = get_soup()
    for a in soup.find_all("a"):
        text = a.get_text(strip=True)

        if "Selection List" in text:
            if text not in old_data["selection_list"]:
                old_data["selection_list"].append(text)

                send_message("Selection List", text)

# -------- ADVERTISEMENT --------
def check_advertisements():
    soup = get_soup()

    for a in soup.find_all("a"):
        href = a.get("href")
        text = a.get_text(strip=True)

        if href and ".pdf" in href:
            full_link = href if href.startswith("http") else BASE_URL + href

            if full_link not in old_data["advertisement"]:
                old_data["advertisement"].append(full_link)

                title = extract_pdf_title(full_link)

                send_message("New Advertisement", title, full_link)
                send_pdf(full_link, title)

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
