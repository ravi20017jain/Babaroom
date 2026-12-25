import asyncio
from playwright.async_api import async_playwright
rows=[("First","20",'37"','21"',"Personal device"),("Main Cabin Extra","35",'34", bulkhead, exit row','16.6 - 18.7"',"Personal device"),("Main Cabin","135",'30"','16.3 - 18.7"',"Personal device")]
def html(hl_row=None,hl_cols=False):
    tr=""
    for i,r in enumerate(rows):
        cls="hl" if hl_row==i else ""
        c=lambda k,v: f'<td class="{ "hc" if hl_cols and k in (3,4,5) else ""}">{v}</td>'
        tr+=f'<tr class="{cls}"><td class="cl">{r[0]}</td>{c(1,r[1])}{c(2,r[2])}{c(2.5,r[3])}<td class="{ "hc" if hl_cols else ""}">&#10003;</td><td class="{ "hc" if hl_cols else ""}">{r[4]}</td><td class="{ "hc" if hl_cols else ""}">&#10003;</td></tr>'
    return f'''<html><body style="margin:0;width:1920px;height:1080px;background:linear-gradient(160deg,#0b1d3a,#13294f);font-family:Inter,Arial,sans-serif;color:#fff">
<style>table{{border-collapse:collapse;width:1100px}}th{{background:#e9eef5;color:#1b2a41;font-size:21px;padding:15px 8px;text-align:center}}td{{background:#fff;color:#1b2a41;font-size:24px;padding:13px 8px;text-align:center;border-bottom:2px solid #dde3ec}}td.cl{{text-align:left;font-weight:600;padding-left:28px}}
tr.hl td{{background:#ffe27a;font-weight:700}}td.hc{{background:#ffe27a;font-weight:700}}th:first-child{{text-align:left;padding-left:28px}}</style>
<div style="position:absolute;left:410px;top:190px;font-size:46px;font-weight:800">Airbus A321 <span style="font-weight:400;color:#9fb6d9">&nbsp;190 seats</span></div>
<div style="position:absolute;left:410px;top:285px"><table><tr><th>Class</th><th>Seat count</th><th>Seat pitch</th><th>Seat width</th><th>Wi-Fi</th><th>Entertainment</th><th>Power</th></tr>{tr}</table></div>
<div style="position:absolute;left:410px;top:650px;font-size:17px;color:#9fb6d9">Source: American Airlines planes page (aa.com/web/i18n/travel-info/experience/planes/planes.html)</div>
</body></html>'''
thumbhtml='''<html><body style="margin:0;width:1920px;height:1080px;background:linear-gradient(160deg,#0b1d3a,#1b3a6e);font-family:Inter,Arial,sans-serif;color:#fff"><div style="position:absolute;right:120px;top:360px;text-align:right;font-weight:800;font-size:120px;line-height:1.05;color:#ffe27a">190 SEATS<div style="font-size:60px;color:#fff;font-weight:600">20 First \u2022 35 Extra \u2022 135 Main</div></div></body></html>'''
cards={"card_all":dict(),"card_first":dict(hl_row=0),"card_mce":dict(hl_row=1),"card_main":dict(hl_row=2),"card_conn":dict(hl_cols=True)}
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1920,'height':1080})
        for k,v in cards.items():
            await pg.set_content(html(**v)); await pg.screenshot(path=f'img/{k}.png'); 
        await pg.set_content(thumbhtml); await pg.screenshot(path='img/thumbbg.png')
        await b.close()
asyncio.run(main())
from PIL import Image
for k in list(cards)+['thumbbg']: Image.open(f'img/{k}.png').convert('RGB').save(f'img/{k}.jpg',quality=95)
