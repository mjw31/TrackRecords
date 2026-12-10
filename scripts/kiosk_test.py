import asyncio
from playwright.async_api import async_playwright
BODY = open('./lb/leaderboards.json','rb').read()
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        async def setup(w,h,hash=''):
            pg = await b.new_page(viewport={'width':w,'height':h})
            errs=[]; pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type=='error' and 'net::' not in m.text else None)
            async def handler(route):
                u = route.request.url
                if u.endswith('leaderboards.json'): await route.fulfill(body=BODY, content_type='application/json')
                elif u.startswith('http://lb.test/'): await route.fulfill(body=open('./lb/index.html','rb').read(), content_type='text/html')
                else: await route.abort()
            await pg.route('**/*', handler)
            await pg.goto('http://lb.test/index.html'+hash); await pg.wait_for_timeout(800)
            return pg, errs
        pg, errs = await setup(1920,1080)
        print('home:', (await pg.inner_text('#view'))[:300].replace('\n',' | '))
        await pg.screenshot(path='./k_home.png')
        small = await pg.evaluate("""[...document.querySelectorAll('button')].filter(b=>b.offsetParent&&b.getBoundingClientRect().height<44).map(b=>b.textContent.trim()+':'+Math.round(b.getBoundingClientRect().height)).slice(0,10)""")
        print('small targets:', small)
        await pg.click('.t5h >> nth=0'); await pg.wait_for_timeout(200)
        print('event:', (await pg.inner_text('#listCard'))[:300].replace('\n',' | '))
        print('pick:', await pg.inner_text('#pick'))
        bx = await pg.locator('#chart').bounding_box(); await pg.mouse.click(bx['x']+70, bx['y']+bx['height']-40); print('pick0:', await pg.inner_text('#pick'))
        await pg.click('#gradeChips button[data-g="9"]'); print('fr:', (await pg.inner_text('#listCard'))[:200].replace('\n',' | '))
        await pg.click('#gradeChips button[data-cls]'); await pg.click('#mYears button >> nth=0'); print('cls:', (await pg.inner_text('#listCard'))[:200].replace('\n',' | '))
        await pg.screenshot(path='./k_event.png')
        await pg.click('#listCard .nm >> nth=0'); await pg.wait_for_timeout(200)
        print('athlete:', (await pg.inner_text('#view'))[:600].replace('\n',' | ')); print('hash', await pg.evaluate('location.hash'))
        await pg.screenshot(path='./k_ath.png', full_page=True)
        await pg.click('#backBtn'); print('back->', await pg.text_content('#crumb'))
        # relay
        await pg.click('#gSeg button[data-v="1"]')
        await pg.click('#evstrip button:has-text("4x400m Relay")'); print('relay:', (await pg.inner_text('#listCard'))[:300].replace('\n',' | '))
        await pg.click('#findBtn'); await pg.click('#letters button[data-l="H"]')
        print('find H:', (await pg.inner_text('.names'))[:300].replace('\n',' | '))
        await pg.click('.names button:has-text("Napoleon Hernandez")'); print('napoleon:', (await pg.inner_text('#view'))[:500].replace('\n',' | '))
        print('errors', errs)
        pg2, e2 = await setup(1024,768)
        await pg2.screenshot(path='./k_1024.png')
        pg3, e3 = await setup(400,800,'#a1')
        print('deep:', (await pg3.inner_text('#view'))[:150].replace('\n',' | '))
        print('phone scrollW', await pg3.evaluate('document.documentElement.scrollWidth'))
        await pg3.screenshot(path='./k_phone.png', full_page=True)
        print('errors2', e2, e3)
        await b.close()
asyncio.run(main())
