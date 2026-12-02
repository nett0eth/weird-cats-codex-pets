# one-off: turns aplicar.py (v1, 02/12) into v2. Every anchor must match exactly once.
import pathlib
p = pathlib.Path(__file__).parent / 'aplicar.py'; s = p.read_text(encoding='utf-8')
def rep(a, b):
    global s
    assert s.count(a) == 1, a[:60]; s = s.replace(a, b)
rep("VER = 'cx0212'", "VER = 'cx0212b'")
rep("# Final Rush promo and the Last Dance key: both campaigns are over",
    "# v2: the Official mint bar under the header moves into the hero (one line) and into step 2 of \"How to cross\"\n"
    "m = re.search(r'  <style>/\\* OFFICIAL MINT bar.*?</style>\\r?\\n', s, re.S); assert m, 'om style'\n"
    "s = s[:m.start()] + s[m.end():]\n"
    "m = re.search(r'  <!-- OFFICIAL MINT \\(29/11\\) -->.*?</section>\\r?\\n  <script>document\\.getElementById\\(\\'om-copy\\'\\).*?</script>\\r?\\n', s, re.S); assert m, 'om bar'\n"
    "s = s[:m.start()] + s[m.end():]\n"
    "assert 'om-copy' not in s and 'class=\"om' not in s, 'om leftovers'\n"
    "# Final Rush promo and the Last Dance key: both campaigns are over")
rep("x = rep(x, 'a cork board with the spots left, ', 'a cork board, ', what='room og')",
    "x = rep(x, 'a cork board with the spots left, ', 'a cork board, ', what='room og')\n"
    "x = rep(x, 'Inside, a computer prints your ticket. Every friend you bring is <b>+2</b>, and every interaction counts.', 'The printer is off. Inside, your ticket shows the stamp that sets your gate at the Crossing, Dec 3 and 4.', what='door lead')")
rep("assert 'v3r-spots' not in s and 'rd-clock' not in s and '2,022' not in s, 'leftovers'",
    "s = rep(s, 'content=\"The Weirdlist is open · Weird Cats\"', 'content=\"The Crossing: Dec 3 and 4 · Weird Cats\"', n=2, what='og title')\n"
    "assert 'v3r-spots' not in s and 'rd-clock' not in s and '2,022' not in s, 'leftovers'")
p.write_text(s, encoding='utf-8', newline='')
print('aplicar.py is now v2')
