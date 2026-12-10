"""Write streamlit_app/board.html: the kiosk page with its data and logo inlined, so Streamlit can embed it as one file."""
import base64
html = open('lb/index.html', encoding='utf-8').read()
data = open('lb/leaderboards.json', encoding='utf-8').read().replace('</', '<\\/')
old = """    const res = await fetch('leaderboards.json');
    if(!res.ok) throw new Error('HTTP ' + res.status);
    D = await res.json();"""
assert old in html
html = html.replace(old, "    D = JSON.parse(document.getElementById('lbdata').textContent);")
logo = base64.b64encode(open('lb/logo.png', 'rb').read()).decode()
assert 'src="logo.png"' in html
html = html.replace('src="logo.png"', f'src="data:image/png;base64,{logo}"')
html = html.replace('<script>', f'<script type="application/json" id="lbdata">{data}</script>\n<script>', 1)
open('streamlit_app/board.html', 'w', encoding='utf-8').write(html)
