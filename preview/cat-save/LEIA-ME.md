# Find your cat, save it (2026-12-30)

Anyone types a token number on the home ("Find your cat"), sees the cat, and saves it as PNG (800 px) or a head-turn GIF (800 px, 11 frames, made in the browser). No wallet. Copy link gives weirdcats.xyz/?cat=N#rv-find.
Phones: share sheet (Save Image / Save to Photos); fallback = full-size image with "press and hold". Computers: download.
Unminted cats stay hidden: everything comes from /reveal/, which gate.php already 404s above totalSupply.

Deploy (needs Netto's ok): upload cat-save.js to public_html/, then in public_html/index.html add right after the reveal-home.js script tag:
  <script src="./cat-save.js?v=cs1230b" defer></script>
Back up index.html first. Purge CDN.

LIVE 2026-12-30 ~16:45 UTC (Netto ok on card). public_html/cat-save.js + index.html line 53 `<script src="./cat-save.js?v=cs1230b" defer></script>`.
Undo: delete that one line from index.html (no other change was made). Note: the CDN serves images/N.png as WebP to some browsers, so the script redraws it to a real PNG.

12-30 ~17:20 UTC also live: /make/ opens by number (makers.js?v=mk1230, edits made in place on the server), "Open in Makers" button (cat-save v=cs1230c), menu badge "Makers No wallet".
