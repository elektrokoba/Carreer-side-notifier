import json
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import List
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

CAREER_URL = "https://aimotive.com/career"
JOB_URL_PREFIX = "https://aimotive.com/w/"
STATE_PATH = Path("data/jobs_seen.json")
TIMEOUT_SECONDS = 20


@dataclass(frozen=True)
class Job:
    title: str
    url: str


def fetch_jobs() -> List[Job]:
    response = requests.get(CAREER_URL, timeout=TIMEOUT_SECONDS)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    jobs: list[Job] = []
    seen_urls: set[str] = set()

    for anchor in soup.select("a[href]"):
        href = anchor.get("href", "").strip()
        absolute_href = urljoin(CAREER_URL, href)
        if not (href.startswith("/w/") or absolute_href.startswith(JOB_URL_PREFIX)):
            continue

        url = absolute_href
        if url in seen_urls:
            continue

        title = " ".join(anchor.get_text(" ", strip=True).split())
        if not title or title.lower() in {"details & apply", "open positions"}:
            continue

        jobs.append(Job(title=title, url=url))
        seen_urls.add(url)

    jobs.sort(key=lambda job: job.title.lower())
    return jobs


def load_seen_urls() -> set[str]:
    if not STATE_PATH.exists():
        return set()

    with STATE_PATH.open("r", encoding="utf-8") as handle:
        payload = json.load(handle)

    return set(payload.get("seen_urls", []))


def save_seen_urls(urls: set[str]) -> None:
    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with STATE_PATH.open("w", encoding="utf-8") as handle:
        json.dump({"seen_urls": sorted(urls)}, handle, indent=2)


def notify_mac(title: str, message: str) -> None:
    safe_title = title.replace('"', '\\"')
    safe_message = message.replace('"', '\\"')
    script = f'display notification "{safe_message}" with title "{safe_title}"'
    subprocess.run(["osascript", "-e", script], check=False)


def main() -> int:
    jobs = fetch_jobs()
    current_urls = {job.url for job in jobs}
    seen_urls = load_seen_urls()

    if not seen_urls:
        save_seen_urls(current_urls)
        print(f"Initialized with {len(current_urls)} jobs. No notification sent on first run.")
        return 0

    new_jobs = [job for job in jobs if job.url not in seen_urls]

    if new_jobs:
        print("New opportunities found:")
        for job in new_jobs:
            print(f"- {job.title} | {job.url}")

        preview = "; ".join(job.title for job in new_jobs[:3])
        remaining = len(new_jobs) - 3
        if remaining > 0:
            preview += f" (+{remaining} more)"

        notify_mac(
            title="aiMotive careers update",
            message=f"{len(new_jobs)} new role(s): {preview}",
        )
    else:
        print("No new roles.")

    save_seen_urls(current_urls)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
