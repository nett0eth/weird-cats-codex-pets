# THE CROSSING (02/12): new home + every Weirdlist spots counter says CLOSED.
# Run on FRESH copies of the live files, downloaded into ./live/ with the same paths as on the server:
#   live/index.html
#   live/weirdlist/room-v2/index.html, room.js, rules.js
#   live/weirdlist/room-v2/terminal/index.html, terminal.js
# Output goes to ./stage/public_html/ (same paths), plus crossing-home.css/js and assets/crossing/ already in ./public_html/.
# Every replacement must match exactly once (assert), so a changed live file stops the script instead of half-patching it.
import pathlib, re, shutil
H = pathlib.Path(__file__).parent
LIVE, OUT = H / 'live', H / 'stage' / 'public_html'
VER = 'cx0212e'
OS = 'https://opensea.io/collection/weirdcats-nft/overview'

def rd(p): return (LIVE / p).read_text(encoding='utf-8')
def wr(p, s):
    f = OUT / p; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(s, encoding='utf-8', newline='')
def rep(s, a, b, n=1, what=''):
    c = s.count(a); assert c == n, f'{what}: expected {n}, found {c}: {a[:70]}'
    return s.replace(a, b)

# ---------- 1. HOME ----------
s = rd('index.html')
nl = '\r\n' if '\r\n' in s else '\n'
HERO = (H / 'crossing-section.html').read_text(encoding='utf-8').replace('\r\n', '\n').replace('\n', nl)
# swap the roadmap deck section (and its css/js) for the Crossing section
a = s.index('    <!-- ROADMAP DECK (lab 27/11)'); b = s.index('    <!-- Second section: a corridor of doors')
s = s[:a] + HERO + nl + nl + s[b:]
s = rep(s, '<link rel="stylesheet" href="./roadmap-deck.css?v=lab6">', f'<link rel="stylesheet" href="./crossing-home.css?v={VER}">', what='home css')
s = rep(s, '<script src="./roadmap-deck.js?v=lab6" defer></script>', f'<script src="./crossing-home.js?v={VER}" defer></script>', what='home js')
s = rep(s, '<link rel="preload" as="image" href="./assets/roadmap-deck/terminal.webp" fetchpriority="high">', '<link rel="preload" as="image" href="./assets/crossing/portal.webp" fetchpriority="high">', what='preload')
# v2: the Official mint bar under the header moves into the hero (one line) and into step 2 of "How to cross"
m = re.search(r'  <style>/\* OFFICIAL MINT bar.*?</style>\r?\n', s, re.S); assert m, 'om style'
s = s[:m.start()] + s[m.end():]
m = re.search(r'  <!-- OFFICIAL MINT \(29/11\) -->.*?</section>\r?\n  <script>document\.getElementById\(\'om-copy\'\).*?</script>\r?\n', s, re.S); assert m, 'om bar'
s = s[:m.start()] + s[m.end():]
assert 'om-copy' not in s and 'class="om' not in s, 'om leftovers'
# Final Rush promo and the Last Dance key: both campaigns are over
s = re.sub(r'  <!-- FINAL RUSH promo \(13/11\)[^\n]*\n', '', s)
s = rep(s, '<link rel="stylesheet" href="/rush-promo.css">', '', what='rush css')
s = rep(s, '<script src="/rush-promo.js" defer></script>', '', what='rush js')
m = re.search(r'  <style>/\* LAST DANCE menu key.*?</style>\r?\n', s, re.S); assert m, 'last dance style'
s = s[:m.start()] + s[m.end():]
# header: the Weirdlist "Open" key becomes the mint key; the ticket stays one click away
m = re.search(r'<a class="v3r-menu-wl" href="\./weirdlist/room-v2/">.*?</a>', s, re.S); assert m, 'menu key'
s = s[:m.start()] + f'<a class="cx-key" href="{OS}" target="_blank" rel="noopener"><span class="cx-kdot"></span><span class="cx-kt">The Crossing · Dec 3</span></a>{nl}      <a class="holo" href="./weirdlist/room-v2/">Your ticket</a>' + s[m.end():]
# corridor door of the Weirdlist: closed
m = re.search(r'<a class="door door-wl" href="\./weirdlist/room-v2/" data-state="live">(.*?)</a>', s, re.S); assert m, 'wl door'
door = m.group(0).replace('data-state="live"', 'data-state="soon"').replace('<span class="led">Open</span>', '<span class="led">Closed</span>')
door = re.sub(r'<span class="door-tip">.*?</span>', '<span class="door-tip">The printer is off. Check your ticket and your phase.</span>', door)
s = s[:m.start()] + door + s[m.end():]
# no supply number, no "soon", no spots left in the texts
s = rep(s, '<b>2,022 Genesis pixel cats</b>, imagined in 2022 by @nett0eth. Minting soon on Robinhood Chain.', '<b>Genesis pixel cats</b>, imagined in 2022 by @nett0eth. The Crossing: Dec 3 and 4 on OpenSea, Robinhood Chain.', what='win lead')
s = s.replace('2,022 Genesis pixel cats, soon on Robinhood Chain.', 'Genesis pixel cats on Robinhood Chain. The Crossing: Dec 3 and 4 on OpenSea.')
s = s.replace('Print your ticket on the computer. Every friend who prints with your link: +2 tickets. 2,022 Weird Cats, next stop Robinhood Chain.', 'The Crossing: the Weird Cats Genesis mint on Robinhood Chain, Dec 3 and 4 on OpenSea.')
s = s.replace('a cork board with the spots left, ', 'a cork board, ')
s = rep(s, 'content="The Weirdlist is open · Weird Cats"', 'content="The Crossing: Dec 3 and 4 · Weird Cats"', n=2, what='og title')
assert 'v3r-spots' not in s and 'rd-clock' not in s and '2,022' not in s, 'leftovers'
wr('index.html', s)

# ---------- 2. ROOM (weirdlist/room-v2) ----------
r = rd('weirdlist/room-v2/room.js')
r = rep(r, '<b>${fmt(t.left)}</b><span class="ds-of">of ${fmt(t.total)}</span><i class="ds-bar" title="${fmt(t.total - t.left)} taken"><i style="width:${t.total ? Math.round(100 * (t.total - t.left) / t.total) : 0}%"></i></i></div>',
        '<b>Closed</b><span class="ds-of">Dec 3</span></div>', what='door tiles')
r = rep(r, '<b>${fmt(t.left)}</b><span class="ps-of">of ${fmt(t.total)}</span></div>', '<b>Closed</b><span class="ps-of">Dec 3 on OpenSea</span></div>', what='product tiles')
r = rep(r, "if (!member && by.free) moreBtn.textContent = `${fmt(by.free.left)} free mints left · how to join`;", "moreBtn.textContent = 'Weirdlist closed · how it worked';", what='more btn')
r = rep(r, "moreBtn.textContent = 'Share your link · spots';", "moreBtn.textContent = 'Weirdlist closed · how it worked';", what='more btn member')
r = rep(r, "import { openRules } from './rules.js';", f"import {{ openRules }} from './rules.js?v={VER}';", what='rules import')
# v3 (Netto 02/12): the spots card is gone from the room: the tiles at the door and in the ticket block stay hidden
r = rep(r, "  $('#door-spots').hidden = false;\n", "", what='door spots hidden')
r = rep(r, "  $('#product-spots').hidden = false;\n", "", what='product spots hidden')
wr('weirdlist/room-v2/room.js', r)

u = rd('weirdlist/room-v2/rules.js')
u = rep(u, "+ `<b>${live ? fmt(live.left) : '&nbsp;'}</b><span class=\"ds-of\">${live ? `of ${fmt(live.total)}` : '&nbsp;'}</span></div>`;", "+ '<b>Closed</b><span class=\"ds-of\">&nbsp;</span></div>';", what='rules tiles')
u = rep(u, '<h3 class="wl-h3" id="rules-spots">Spots left</h3>', '<h3 class="wl-h3" id="rules-spots">Weirdlist closed</h3>', what='rules h3')
u = rep(u, '<p class="wl-note">Free mints go to the top of the ranking. Then GTD. Then FCFS.</p>', '<p class="wl-note">The printer closed on 1 Dec, 00:00 UTC. Free mints went to the top of the ranking, then GTD, then FCFS. Your stamp is on your ticket.</p>', what='rules note')
u = rep(u, '<div class="wl-spots" id="rules-tiers">', '<div class="wl-spots" id="rules-tiers" hidden style="display:none">', what='rules tiles hidden')
wr('weirdlist/room-v2/rules.js', u)

x = rd('weirdlist/room-v2/index.html')
x = rep(x, '>Spots left · how to join</button>', '>Weirdlist closed · how it worked</button>', what='room btn')
x = rep(x, '<p class="door-spots-k">Spots left</p>', '<p class="door-spots-k">Weirdlist closed</p>', what='door title')
x = rep(x, 'aria-label="Spots left"', 'aria-label="Weirdlist closed"', n=2, what='room aria')
x = rep(x, 'a cork board with the spots left, ', 'a cork board, ', what='room og')
x = rep(x, 'Inside, a computer prints your ticket. Every friend you bring is <b>+2</b>, and every interaction counts.', 'The printer is off. Inside, your ticket shows the stamp that sets your gate at the Crossing, Dec 3 and 4.', what='door lead')
x, k = re.subn(r'src="room\.js\?v=[0-9a-f]+"', f'src="room.js?v={VER}"', x); assert k == 1, 'room.js version'
x = rep(x, '2,022 Weird Cats, next stop Robinhood Chain', 'The Crossing: Dec 3 and 4 on OpenSea, Robinhood Chain', n=3, what='room metas')
x = rep(x, '2,022 cats. Next stop: Robinhood Chain.', 'The Crossing: Dec 3 and 4 on OpenSea.', what='product sub')
x = rep(x, 'content="The Weirdlist is open. ', 'content="The Weirdlist is closed. ', what='room desc')
assert '2,022' not in x, 'room 2,022'
wr('weirdlist/room-v2/index.html', x)

# ---------- 3. TERMINAL (the desk): the SPOTS LEFT sheet on the cork board says CLOSED ----------
t = rd('weirdlist/room-v2/terminal/terminal.js')
t = rep(t, "el.classList.toggle('long', t.left >= 1000 || t.total >= 1000);", "el.classList.add('long');   // Weirdlist closed 01/12: no counts", what='term long')
t = rep(t, "el.innerHTML = `${t.left}<small>/${t.total}</small>`;", "el.textContent = 'CLOSED';", what='term value')
wr('weirdlist/room-v2/terminal/terminal.js', t)
y = rd('weirdlist/room-v2/terminal/index.html')
y = rep(y, 'aria-label="Spots left: how to join"', 'aria-label="Weirdlist closed"', what='term aria')
y, k = re.subn(r'src="terminal\.js\?v=[0-9a-f]+"', f'src="terminal.js?v={VER}"', y); assert k == 1, 'terminal.js version'
y = rep(y, '2,022 Weird Cats are crossing to Robinhood Chain.', 'The Weird Cats are crossing to Robinhood Chain.', what='term desc')
assert '2,022' not in y, 'terminal 2,022'
wr('weirdlist/room-v2/terminal/index.html', y)

# ---------- 4. new files ----------
for f in ['crossing-home.css', 'crossing-home.js', 'assets/crossing/portal.webp', 'assets/crossing/carrier.webp']:
    (OUT / f).parent.mkdir(parents=True, exist_ok=True); shutil.copy(H / 'public_html' / f, OUT / f)
print('ok:', *[str(p.relative_to(OUT)) for p in sorted(OUT.rglob('*')) if p.is_file()], sep='\n  ')
