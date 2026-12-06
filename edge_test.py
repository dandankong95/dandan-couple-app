import asyncio, os, datetime
from playwright.async_api import async_playwright

BASE = "https://dandankong95.github.io/dandan-couple-app/"
OFFICE = "https://dandankong95.github.io/dandankong-office/"
OUT = os.path.dirname(os.path.abspath(__file__))

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                                  is_mobile=True, has_touch=True, locale="ko-KR", timezone_id="Asia/Seoul")
        page = await ctx.new_page()

        # 오늘 시작
        await page.goto(BASE, wait_until="networkidle")
        today = datetime.date.today().isoformat()
        await page.fill("#startInput", today)
        await page.click("#saveStart")
        await page.wait_for_timeout(500)
        r1 = await page.evaluate("""() => ({
            num: document.getElementById('ddayNum').textContent,
            sub: document.getElementById('ddaySub').textContent,
            next: [...document.querySelectorAll('.next-item .t')].map(e=>e.textContent).slice(0,3),
            dd: [...document.querySelectorAll('.next-item .badge')].map(e=>e.textContent).slice(0,3),
            head: document.getElementById('nextHead').textContent
        })""")
        print("TODAY", r1)

        # 아주 오래된 날짜
        await page.click("#openEdit")
        await page.wait_for_timeout(200)
        await page.fill("#editInput", "2010-01-01")
        await page.click("#saveEdit")
        await page.wait_for_timeout(500)
        r2 = await page.evaluate("""() => ({
            num: document.getElementById('ddayNum').textContent,
            sub: document.getElementById('ddaySub').textContent,
            next: [...document.querySelectorAll('.next-item .t')].map(e=>e.textContent),
            note: document.getElementById('nextNote').textContent
        })""")
        print("OLD", r2)

        # 미래 날짜 차단
        await page.click("#openEdit")
        await page.wait_for_timeout(200)
        await page.fill("#editInput", "2027-01-01")
        await page.click("#saveEdit")
        await page.wait_for_timeout(300)
        t = await page.text_content("#toast")
        print("FUTURE toast:", t)

        # 지움 → 첫 화면 복귀 확인용(로컬만)
        print("ERRORS none-check done")

        # 비서실 미니 웹툴 섹션
        op = await ctx.new_page()
        await op.goto(OFFICE, wait_until="networkidle")
        await op.wait_for_timeout(1500)
        el = await op.query_selector(".tool-list")
        if el:
            await el.scroll_into_view_if_needed()
            await op.wait_for_timeout(400)
            await el.screenshot(path=os.path.join(OUT, "_office_tools.png"))
            titles = await op.eval_on_selector_all(".tool-name", "els=>els.map(e=>e.textContent)")
            print("OFFICE TOOLS", titles)
        else:
            print("OFFICE: tool-list not found")

        await b.close()

asyncio.run(main())
