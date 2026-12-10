import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width':1280,'height':900})
        errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.route('**/*', lambda r: r.abort() if not r.request.url.startswith('file:') else r.continue_())
        import os; await pg.goto('file://' + os.path.abspath('site/index.html'))
        combos=[('All','All','All'),('Individual','All','All'),('Relay','All','All'),('Relay','Boys','Indoor'),('Relay','All','XC'),('All','Girls','Outdoor')]
        for t,g,s in combos:
            for sel,v in [('#tchips [data-t="%s"]'%t,0),('#gchips [data-g="%s"]'%g,0),('#chips [data-s="%s"]'%s,0)]:
                await pg.click(sel)
            h=await pg.text_content('#headline'); bib=await pg.inner_text('#bibs'); l=await pg.inner_text('#lanes'); ev=await pg.text_content('#eventTitle')
            print(t,g,s,'|',h,'|',' / '.join(bib.split('\n')[:4]),'|',l.split('\n')[:3],'|',ev)
        await pg.click('#tchips [data-t="All"]'); await pg.click('#gchips [data-g="All"]'); await pg.click('#chips [data-s="All"]')
        await pg.click('#evs .ev[data-e="4x800m Relay"]')
        print((await pg.inner_text('#eventPanel'))[:300])
        await pg.select_option('#who', label=None, index=0)
        print('sheet first option:', (await pg.inner_text('#sheet'))[:120])
        await pg.screenshot(path='./relays_wide.png', full_page=True)
        await pg.set_viewport_size({'width':400,'height':900}); await pg.wait_for_timeout(300)
        print('scrollW', await pg.evaluate('document.documentElement.scrollWidth'))
        await pg.screenshot(path='./relays_phone.png', full_page=True)
        print('errors', errs); await b.close()
asyncio.run(main())
