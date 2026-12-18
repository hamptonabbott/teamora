"""Open a Streamlit Community Cloud app in headless Chromium so it counts as a visit.

If the app is asleep, click "Yes, get this app back up!" and wait for it to start.
Exits with an error (so the GitHub Action shows red) if the app doesn't come up.
"""
import re
import sys

from playwright.sync_api import TimeoutError as PlaywrightTimeout
from playwright.sync_api import sync_playwright

URL = sys.argv[1] if len(sys.argv) > 1 else "https://teamora.streamlit.app/"
WAKE_BUTTON = re.compile(r"get this app back up", re.I)


def main() -> int:
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(URL, wait_until="domcontentloaded", timeout=60_000)
        page.wait_for_timeout(5_000)

        button = page.get_by_role("button", name=WAKE_BUTTON)
        if button.count() > 0 and button.first.is_visible():
            print("App was asleep. Clicking the wake-up button.")
            button.first.click()
            try:
                button.first.wait_for(state="hidden", timeout=180_000)
            except PlaywrightTimeout:
                print("ERROR: app did not wake up within 3 minutes.")
                browser.close()
                return 1
            page.wait_for_timeout(20_000)  # let the app finish booting
            print("App is awake.")
        else:
            page.wait_for_timeout(20_000)  # stay connected long enough to count as a session
            print("App was already awake. Visit recorded.")

        browser.close()
        return 0


if __name__ == "__main__":
    sys.exit(main())
