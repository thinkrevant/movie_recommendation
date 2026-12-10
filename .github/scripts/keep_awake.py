"""Open the CineMatch Streamlit app in a real (headless) browser so it doesn't fall asleep.
If it is already asleep, click the "Yes, get this app back up!" button.

A simple HTTP request is not enough: it only returns a static page and never starts the app.
A real browser runs the page's JavaScript and opens the connection that wakes it up."""
import re
import sys

from playwright.sync_api import sync_playwright

APP_URL = "https://cinematch01.streamlit.app/"
WAKE_TEXT = re.compile("get this app back up", re.IGNORECASE)


def find_wake_button(page):
    # the button can be on the main page or inside a frame, so check all of them
    for frame in page.frames:
        button = frame.get_by_role("button", name=WAKE_TEXT)
        if button.count() > 0:
            return button.first
    return None


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(APP_URL, wait_until="domcontentloaded", timeout=120_000)
        page.wait_for_timeout(10_000)                  # let the page load

        button = find_wake_button(page)
        if button is None:
            print("CineMatch is awake.")
        else:
            print("CineMatch was asleep. Clicking the wake-up button...")
            button.click()
            page.wait_for_timeout(90_000)              # starting up takes a minute or two
            if find_wake_button(page) is not None:
                print("The app still looks asleep. Open it yourself and check Manage app -> logs.")
                browser.close()
                sys.exit(1)                            # marks the run as failed, so GitHub emails you
            print("CineMatch is awake again.")

        page.wait_for_timeout(15_000)                  # stay a moment so the visit counts
        browser.close()


if __name__ == "__main__":
    main()
