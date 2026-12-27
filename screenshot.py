"""Capture a local demo using a synthetic account and document."""
import secrets
from pathlib import Path
from tempfile import TemporaryDirectory
from docx import Document
from playwright.sync_api import sync_playwright
with sync_playwright() as playwright, TemporaryDirectory() as temp:
    browser=playwright.chromium.launch()
    page=browser.new_page(viewport={"width":1440,"height":980})
    page.goto("http://127.0.0.1:5173/register")
    page.locator("#full_name").fill("Demo Student")
    page.locator("#username").fill("student"+secrets.token_hex(4))
    page.locator("#email").fill("study"+secrets.token_hex(4)+"@example.org")
    page.locator("#password").fill(secrets.token_urlsafe(18))
    page.locator('button[type="submit"]').click()
    page.wait_for_url("**/dashboard")
    doc=Document()
    doc.add_paragraph("Linear regression predicts continuous values from features. Classification assigns examples to classes. Regularization can reduce overfitting. Validation measures performance on held-out examples.")
    path=Path(temp)/"Machine Learning.docx"
    doc.save(path)
    page.locator('input[type="file"]').first.set_input_files(path)
    page.get_by_role("button",name="Upload",exact=True).click()
    page.get_by_label("Document",exact=True).locator("option").nth(1).wait_for(state="attached")
    page.get_by_label("Document",exact=True).select_option(index=1)
    page.get_by_label("Question",exact=True).fill("What does linear regression predict?")
    page.get_by_text("Ask question",exact=True).click()
    page.get_by_text("From your notes",exact=False).first.wait_for()
    page.evaluate("window.scrollTo(0,0)")
    page.screenshot(path="screens/study.png",full_page=True,animations="disabled")
    browser.close()
