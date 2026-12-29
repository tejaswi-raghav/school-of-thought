import asyncio,pathlib,sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch()
        for w,h in [(1440,900),(390,844)]:
            pg=await br.new_page(viewport={'width':w,'height':h});er=[]
            pg.on('console',lambda m:er.append(m.text) if m.type=='error' else None);pg.on('pageerror',lambda e:er.append(str(e)))
            await pg.goto(sys.argv[1] if len(sys.argv)>1 else (pathlib.Path(__file__).parent.parent/'public/index.html').as_uri())
            H=await pg.evaluate('document.documentElement.scrollHeight')
            for y in range(0,H,350): await pg.evaluate(f'scrollTo(0,{y})');await pg.wait_for_timeout(170)
            await pg.wait_for_timeout(3000);await pg.evaluate('scrollTo(0,0)')
            await pg.screenshot(path=f'/tmp/live{w}.png',full_page=True)
            print(w,H,'overflow',await pg.evaluate('document.documentElement.scrollWidth-innerWidth'),'unrevealed',await pg.locator('.ink:not(.in)').count(),er)
            await pg.click('#sit');await pg.wait_for_timeout(900);print(await pg.inner_text('#next'))
        await br.close()
asyncio.run(main())
