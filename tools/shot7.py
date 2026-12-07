from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    page = b.new_context(viewport={'width': 1100, 'height': 900}).new_page()
    page.goto('http://127.0.0.1:8765/index.html')
    page.wait_for_function("document.getElementById('plotTitle').textContent.includes('conexiones entre')", timeout=60000)
    d = page.locator('details.about'); d.scroll_into_view_if_needed()
    d.locator('summary').click(); page.wait_for_timeout(400)
    d.scroll_into_view_if_needed()
    d.screenshot(path='../shots5/about.png')
    print(page.inner_text('details.about')[:1800])
    b.close()
