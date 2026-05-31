from bs4 import BeautifulSoup, NavigableString
import re
from selenium import webdriver
import time
import json
def extract_text(tag):

    parts = []

    for child in tag.children:

        # text node
        if isinstance(child, NavigableString):

            text = str(child)

            if text.strip():
                parts.append(text)

        # tag node
        else:

            text = child.get_text()

            if text.strip():
                parts.append(text)

    # nối LIỀN
    text = "".join(parts)

    # clean spaces
    text = re.sub(r"\s+", " ", text)

    # remove space trước dấu câu
    text = re.sub(r"\s+([,.;:])", r"\1", text)

    return text.strip()

def get_content(link):

    driver = webdriver.Chrome()

    driver.get(link)

    time.sleep(5)

    soup = BeautifulSoup(driver.page_source, "html.parser")

    content_div = soup.find("div", class_="content1")

    if not content_div:
        driver.quit()
        return None

    paragraphs = content_div.find_all("p")

    results = []

    # metadata variables
    current_chapter = None
    current_article = None

    for p in paragraphs:

        text = extract_text(p)

        if not text:
            continue

        # =========================
        # CHƯƠNG
        # =========================

        chapter_match = re.match(
            r"^(Chương|CHƯƠNG)\s+([IVXLC]+)",
            text
        )

        if chapter_match:

            current_chapter = text

            continue

        # =========================
        # ĐIỀU
        # =========================

        article_match = re.match(
            r"^Điều\s+(\d+)\.\s*(.*)",
            text
        )

        if article_match:

            # save previous article
            if current_article:
                results.append(current_article)

            current_article = {
                "chapter": current_chapter,
                "article_number": article_match.group(1),
                "title": article_match.group(2).strip(),
                "content": [],
                "source_url": link
            }

            continue

        # =========================
        # CONTENT
        # =========================

        if current_article:

            current_article["content"].append(text)

# append last article
    if current_article:
        results.append(current_article)

    driver.quit()

    return results


URL_Social_Insurance = "https://thuvienphapluat.vn/van-ban/Bao-hiem/Luat-Bao-hiem-xa-hoi-2024-557190.aspx"
URL_Tax ="https://thuvienphapluat.vn/van-ban/Thue-Phi-Le-Phi/Luat-Thue-thu-nhap-ca-nhan-2025-so-109-2025-QH15-665870.aspx"
URL_Labor_Law = "https://thuvienphapluat.vn/van-ban/Lao-dong-Tien-luong/Bo-Luat-lao-dong-2019-333670.aspx"
# data = get_content(URL_Labor_Law)

# # save to JSON file
# with open("../data/raw/labor_law/legal_articles.jsonl","w",encoding="utf-8") as f:
#     for item in data:
#         f.write(json.dumps(item,ensure_ascii=False) + "\n")
# data = get_content(URL_Tax)
# with open("../data/raw/tax/personal_income.jsonl","w",encoding="utf-8") as f:
#     for item in data:
#         f.write(json.dumps(item,ensure_ascii=False) + "\n")
data = get_content(URL_Social_Insurance)
with open("../data/raw/social_insurance/social_insurance_articles.jsonl","w",encoding="utf-8") as f:
    for item in data:
        f.write(json.dumps(item,ensure_ascii=False) + "\n")

print("Done!")