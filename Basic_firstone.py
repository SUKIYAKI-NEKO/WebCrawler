import random
import time
import yt_dlp

BASE_OPTS = {
    "quiet": True,
    "no_warnings": True,
    "ignoreerrors": True,
    "extractor_retries": 5,
    "ignore_no_formats_error": True,
}

LIST_OPTS = {
    **BASE_OPTS,
    "extract_flat": True,
}

DETAIL_OPTS = {
    **BASE_OPTS,
    "extract_flat": False,
}

TYPE_SUFFIX = {
    1: "/videos",
    2: "/shorts",
    3: "/streams",
}


def build_tab_url(raw_url: str, c_type: int) -> str:
    clean_url = raw_url.strip().rstrip("/")
    suffix = TYPE_SUFFIX.get(c_type, "/streams")
    # 避免重複加上分頁後綴
    for s in TYPE_SUFFIX.values():
        if clean_url.endswith(s):
            return clean_url
    return f"{clean_url}{suffix}"


def collect_video_urls(tab_url: str, limit: int, keyword: str | None = None) -> list[str]:
    urls: list[str] = []
    kw = keyword.strip() if keyword else None

    with yt_dlp.YoutubeDL(LIST_OPTS) as ydl:
        try:
            channel_info = ydl.extract_info(tab_url, download=False)
            if not channel_info:
                print("無法取得頻道資訊（可能為空或被限制）。")
                return urls

            name = channel_info.get("channel") or channel_info.get("uploader") or "未知頻道"
            subs = channel_info.get("channel_follower_count")
            print(f"頻道名稱: {name}")
            print(f"訂閱數: {subs if subs is not None else '未知'} 人")

            entries = channel_info.get("entries") or []
            for entry in entries:
                if not entry:
                    continue
                title = entry.get("title") or ""
                url = entry.get("url") or entry.get("webpage_url")
                if not url:
                    continue

                if "週表" in title:
                    continue
                if kw and kw not in title:
                    continue

                urls.append(url)
                if len(urls) >= limit:
                    break

            print(f"共篩選出 {len(urls)} 部影片")
        except Exception as e:
            print(f"無法讀取此頻道: {e}")

    return urls


def inspect_videos(urls: list[str]) -> None:
    if not urls:
        print("沒有可處理的影片網址。")
        return

    with yt_dlp.YoutubeDL(DETAIL_OPTS) as ydl:
        for idx, url in enumerate(urls, start=1):
            time.sleep(random.uniform(2.0, 4.5))
            print(f"--- 第 {idx} 部 ---")
            print(f"網址: {url}")

            try:
                info = ydl.extract_info(url, download=False)
                if not info:
                    print("無法取得影片詳細資訊，已跳過。\n")
                    continue

                title = info.get("title") or "無標題"
                uploader = info.get("uploader") or "未知"
                live_status = info.get("live_status")
                is_live = bool(info.get("is_live"))

                print(f"標題: {title}")
                print(f"Vtuber: {uploader}")

                if live_status == "is_upcoming":
                    print("狀態: 即將直播\n")
                    continue

                print(f"上傳時間: {info.get('upload_date') or '未知'}")
                print(f"按讚次數: {info.get('like_count') if info.get('like_count') is not None else '未知'}")
                print(f"直播狀態: {'直播中' if is_live else '未直播'}")

                if "會限" in title:
                    print("觀看資訊: 會員限定直播")
                elif is_live:
                    print(f"直播觀看人數: {info.get('concurrent_view_count') or '未知'}")
                else:
                    print(f"觀看次數: {info.get('view_count') if info.get('view_count') is not None else '未知'}")

                tags = info.get("tags")
                if tags:
                    print("標籤:", " / ".join(tags))
                else:
                    print("標籤: 無")

                categories = info.get("categories")
                if categories:
                    print("分類:", " / ".join(categories))
                else:
                    print("分類: 無")

                if live_status == "was_live":
                    print("補充: 已結束直播")

                print()
            except Exception as e:
                print(f"處理 {url} 時發生意外錯誤: {e}\n")
                continue


def main() -> None:
    raw_channel = input("輸入頻道網址: ")
    try:
        c_type = int(input("輸入抓取影片類型(1:影片、2:短片、3:直播): "))
        number = int(input("幾部影片: "))
    except ValueError:
        print("影片類型與數量必須輸入整數。")
        return

    k_wordopt = input("是否篩選關鍵字 (yes/no): ").strip().lower()
    keyword = input("key word: ").strip() if k_wordopt == "yes" else None

    target_url = build_tab_url(raw_channel, c_type)
    video_urls = collect_video_urls(target_url, limit=max(0, number), keyword=keyword)
    inspect_videos(video_urls)


if __name__ == "__main__":
    main()
