
import json
import time
import re
import html
import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET

from pathlib import Path
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime
from concurrent.futures import ThreadPoolExecutor


# 뉴스 검색 키워드
KEYWORDS = [
    "춘천",
    "춘천 수열에너지",
    "강원 수열클러스터",
    "한국수자원공사",
    "급등",
    "속보",
    "데이터센터"
]

# 검색 기간 및 저장 기사 수
SEARCH_DAYS = 7
MAX_ARTICLES = 50
RETRIES = 3


def clean_text(text):
    text = html.unescape(text or "")
    return re.sub(r"\s+", " ", text).strip()


def fetch_keyword(keyword):

    query = f"{keyword} when:{SEARCH_DAYS}d"

    params = urllib.parse.urlencode({
        "q": query,
        "hl": "ko",
        "gl": "KR",
        "ceid": "KR:ko"
    })

    url = f"https://news.google.com/rss/search?{params}"

    headers = {
        "User-Agent": "Mozilla/5.0",
        "Accept": "application/rss+xml, application/xml, text/xml",
        "Accept-Language": "ko-KR,ko;q=0.9",
        "Cache-Control": "no-cache"
    }

    last_error = None

    for attempt in range(RETRIES):

        try:
            request = urllib.request.Request(
                url,
                headers=headers
            )

            with urllib.request.urlopen(
                request,
                timeout=25
            ) as response:
                xml_data = response.read()

            root = ET.fromstring(xml_data)

            channel = root.find("channel")

            if channel is None:
                raise ValueError("RSS 형식 오류")

            articles = []
            seen = set()

            cutoff = datetime.now(timezone.utc) - timedelta(
                days=SEARCH_DAYS
            )

            for item in channel.findall("item"):

                title = clean_text(
                    item.findtext("title", "")
                )

                link = item.findtext("link", "").strip()

                pub_date = item.findtext("pubDate", "")

                source = clean_text(
                    item.findtext("source", "")
                )

                if not title or not link or not pub_date:
                    continue

                if not link.startswith(("https://", "http://")):
                    continue

                try:
                    date = parsedate_to_datetime(pub_date)

                    if date.tzinfo is None:
                        date = date.replace(
                            tzinfo=timezone.utc
                        )

                    date = date.astimezone(timezone.utc)

                except (ValueError, TypeError, OverflowError):
                    continue

                if date < cutoff:
                    continue

                # 제목 뒤에 붙은 언론사명 제거
                suffix = f" - {source}"

                if source and title.endswith(suffix):
                    title = title[:-len(suffix)].strip()

                articles.append({
                    "title": title,
                    "link": link,
                    "source": source,
                    "date": date.isoformat()
                })

            # 최신순 정렬
            articles.sort(
                key=lambda item: item["date"],
                reverse=True
            )

            # 키워드별 중복 기사 제거
            unique_articles = []

            for article in articles:

                key = re.sub(
                    r"\W+",
                    "",
                    article["title"].casefold()
                ) or article["link"]

                if key in seen:
                    continue

                seen.add(key)
                unique_articles.append(article)

            unique_articles = unique_articles[:MAX_ARTICLES]

            print(
                f"[수집 성공] {keyword}: "
                f"{len(unique_articles)}건"
            )

            return {
                "keyword": keyword,
                "items": unique_articles
            }

        except Exception as error:

            last_error = error

            print(
                f"[재시도 {attempt + 1}/{RETRIES}] "
                f"{keyword}: {error}"
            )

            if attempt < RETRIES - 1:
                time.sleep(3 * (attempt + 1))

    raise RuntimeError(
        f"{keyword} 수집 실패: {last_error}"
    )


def main():

    print("뉴스 수집 시작")

    # 최대 3개 키워드 동시 수집
    with ThreadPoolExecutor(max_workers=3) as executor:
        groups = list(
            executor.map(fetch_keyword, KEYWORDS)
        )

    result = {
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "groups": groups
    }

    output = Path("news.json")

    output.write_text(
        json.dumps(
            result,
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8"
    )

    total = sum(
        len(group["items"])
        for group in groups
    )

    print(f"뉴스 수집 완료: 총 {total}건")
    print("news.json 생성 완료")


if __name__ == "__main__":
    main()
