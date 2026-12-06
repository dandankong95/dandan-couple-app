import asyncio, os, json
from playwright.async_api import async_playwright

BASE = "https://dandankong95.github.io/dandan-couple-app/"
OUT = os.path.dirname(os.path.abspath(__file__))
DL = os.path.join(OUT, "..", "..", "downloads")
errors = []

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(
            viewport={"width": 390, "height": 844},
            device_scale_factor=2, is_mobile=True, has_touch=True,
            locale="ko-KR", timezone_id="Asia/Seoul",
        )
        page = await ctx.new_page()
        page.on("console", lambda m: errors.append(m.type + ":" + m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append("pageerror:" + str(e)))

        await page.goto(BASE, wait_until="networkidle")
        await page.wait_for_timeout(900)

        m = await page.evaluate("fetch('manifest.json').then(r=>r.json()).then(j=>j.name+'|'+j.icons.length)")
        print("MANIFEST", m)

        await page.fill("#startInput", "2024-03-09")
        await page.click("#saveStart")
        await page.wait_for_timeout(1200)
        await page.screenshot(path=os.path.join(OUT, "_f1_dday.png"))

        await page.click('.tabs button[data-tab="quiz"]')
        await page.wait_for_timeout(700)
        await page.screenshot(path=os.path.join(OUT, "_f2_quiz.png"))

        await page.click('.tabs button[data-tab="bingo"]')
        await page.wait_for_timeout(600)
        for i in [0,1,2,3,4, 6,7,8, 10,11,12,13,14, 16, 20,21,22]:
            await page.click(f".cell[data-i='{i}']")
            await page.wait_for_timeout(45)
        await page.wait_for_timeout(900)
        await page.screenshot(path=os.path.join(OUT, "_f3_bingo.png"))

        # 스크롤을 내려 하단 추천 영역까지
        await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        await page.wait_for_timeout(700)
        await page.screenshot(path=os.path.join(OUT, "_f4_reco.png"))

        st = await page.evaluate("""() => ({
          stat: document.getElementById('bingoStat').textContent,
          dday: document.getElementById('ddayNum').textContent,
          sw: !!(navigator.serviceWorker && navigator.serviceWorker.controller) ? 'controlled' : 'registered?'
        })""")
        print("STATE", json.dumps(st, ensure_ascii=False))
        print("ERRORS", errors)

        # 공유 카드도 실제 라이브에서 저장
        await page.click('.tabs button[data-tab="quiz"]')
        await page.wait_for_timeout(500)
        async with page.expect_download() as dl:
            await page.click("#saveQImg")
        d = await dl.value
        await d.save_as(os.path.join(OUT, "_f5_card.png"))

        await b.close()

asyncio.run(main())
