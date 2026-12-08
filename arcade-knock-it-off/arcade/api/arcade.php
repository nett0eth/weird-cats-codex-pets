<?php
// Weird Cats Arcade API (Knock It Off).
//   GET  ?a=nonce                 -> { message }                      free personal_sign message
//   POST ?a=login {address, message, signature} -> { address, tokens, revealed }
//   GET  ?a=me                    -> { address, tokens, revealed } or 401
//   GET  ?a=logout
//   GET  ?a=art&id=N              -> PNG of token N, only to its owner and only once ARC_REVEALED is true
//   POST ?a=start {cat}           -> { run, seed }                   holders only, one open run at a time
//   POST ?a=submit {run, taps:[ticks]} -> { score, rank, best }       server replays the run from seed + taps
//   GET  ?a=board[&week=YYYY-Www] -> { week, ends, rows:[{rank, wallet, cat, score}] }
// Sign-in and ownership work exactly like api/makers.php (ecrecover precompile + Transfer logs + ownerOf).
declare(strict_types=1);
require __DIR__ . '/keccak.php';
require __DIR__ . '/kio.php';

// Flip to true on reveal day, after the art folder is in place. Until then no final art is ever served.
const ARC_REVEALED = false;
define('ARC_RPC', getenv('WC_ARCADE_RPC') ?: 'https://rpc.mainnet.chain.robinhood.com');
const ARC_CONTRACT = '0x2e93dfa01ad019f84ba501f2f17d9a9ec3a9b248';
const ARC_FROM_BLOCK = 129001106;
const ARC_LOG_SPAN = 9000000;
const ARC_TRANSFER = '0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef';
const ARC_RECHECK = 600;
const ARC_DAILY_RUNS = 80;            // ranked runs per wallet per UTC day
const ARC_CODEX = ['lucky', 'glitch', 'beanie', 'stereo', 'spectrum', 'tux'];
// token art 1.png .. 1011.png: same folder the makers use (~/_art before their relaunch, public_html/make/_art after)
$ARC_ART = getenv('WC_ARCADE_ART') ?: (is_dir(dirname(__DIR__, 3) . '/_art') ? dirname(__DIR__, 3) . '/_art' : dirname(__DIR__, 2) . '/make/_art');
$ARC_DB = getenv('WC_ARCADE_DB') ?: dirname(__DIR__, 3) . '/arcade-data/arcade.sqlite';

session_name('wcarc');
session_set_cookie_params(['lifetime' => 0, 'path' => '/', 'secure' => !empty($_SERVER['HTTPS']), 'httponly' => true, 'samesite' => 'Lax']);
session_start();

function out(int $code, array $body): void {
    http_response_code($code);
    header('Content-Type: application/json');
    header('Cache-Control: no-store');
    echo json_encode($body);
    exit;
}

function body(): array { return json_decode((string)file_get_contents('php://input'), true) ?: []; }

function db(): PDO {
    global $ARC_DB;
    static $pdo = null;
    if ($pdo) return $pdo;
    if (!is_dir(dirname($ARC_DB))) mkdir(dirname($ARC_DB), 0750, true);
    $pdo = new PDO('sqlite:' . $ARC_DB, null, null, [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION]);
    $pdo->exec('PRAGMA journal_mode=WAL');
    $pdo->exec('CREATE TABLE IF NOT EXISTS runs (id INTEGER PRIMARY KEY, week TEXT, day TEXT, wallet TEXT, cat TEXT,
        score INTEGER, knocked INTEGER, combo INTEGER, ticks INTEGER, seed INTEGER, taps TEXT, created INTEGER, hidden INTEGER DEFAULT 0)');
    $pdo->exec('CREATE INDEX IF NOT EXISTS runs_week ON runs (week, hidden, score)');
    $pdo->exec('CREATE INDEX IF NOT EXISTS runs_day ON runs (wallet, day)');
    return $pdo;
}

function week_key(int $t): string { return gmdate('o-\WW', $t); }
function week_end(string $week): int {
    [$y, $w] = explode('-W', $week);
    $d = new DateTime('now', new DateTimeZone('UTC'));
    $d->setISODate((int)$y, (int)$w, 1)->setTime(0, 0);
    return $d->getTimestamp() + 7 * 86400;
}

function rpc(array $calls): array {
    $batch = [];
    foreach ($calls as $i => [$m, $p]) $batch[] = ['jsonrpc' => '2.0', 'id' => $i, 'method' => $m, 'params' => $p];
    $ch = curl_init(ARC_RPC);
    curl_setopt_array($ch, [CURLOPT_POST => true, CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 20,
        CURLOPT_HTTPHEADER => ['Content-Type: application/json'], CURLOPT_POSTFIELDS => json_encode($batch)]);
    $raw = curl_exec($ch);
    $code = curl_getinfo($ch, CURLINFO_HTTP_CODE);
    curl_close($ch);
    $res = json_decode((string)$raw, true);
    if ($code !== 200 || !is_array($res)) throw new RuntimeException('rpc ' . $code);
    $byId = [];
    foreach ($res as $r) $byId[$r['id']] = $r;
    $outv = [];
    foreach ($calls as $i => $_) {
        if (!isset($byId[$i]) || isset($byId[$i]['error'])) throw new RuntimeException('rpc error');
        $outv[] = $byId[$i]['result'];
    }
    return $outv;
}

function pad32(string $hex): string { return str_pad(strtolower($hex), 64, '0', STR_PAD_LEFT); }

function recover(string $message, string $sig): ?string {
    $sig = strtolower(preg_replace('/^0x/', '', $sig));
    if (!preg_match('/^[0-9a-f]{130}$/', $sig)) return null;
    $r = substr($sig, 0, 64); $s = substr($sig, 64, 64); $v = hexdec(substr($sig, 128, 2));
    if ($v < 27) $v += 27;
    if ($v !== 27 && $v !== 28) return null;
    $hash = bin2hex(wc_keccak256("\x19Ethereum Signed Message:\n" . strlen($message) . $message));
    [$res] = rpc([['eth_call', [['to' => '0x0000000000000000000000000000000000000001', 'data' => '0x' . $hash . pad32(dechex($v)) . $r . $s], 'latest']]]);
    $res = preg_replace('/^0x/', '', (string)$res);
    if (strlen($res) !== 64 || trim($res, '0') === '') return null;
    return '0x' . substr($res, 24);
}

function owned(string $addr): array {
    $addr = strtolower($addr);
    [$head] = rpc([['eth_blockNumber', []]]);
    $head = hexdec($head);
    $topic = '0x' . pad32(substr($addr, 2));
    $calls = [];
    for ($b = ARC_FROM_BLOCK; $b <= $head; $b += ARC_LOG_SPAN + 1) {
        $calls[] = ['eth_getLogs', [['address' => ARC_CONTRACT, 'fromBlock' => '0x' . dechex($b),
            'toBlock' => '0x' . dechex(min($head, $b + ARC_LOG_SPAN)), 'topics' => [ARC_TRANSFER, null, $topic]]]];
    }
    $ids = [];
    foreach (rpc($calls) as $logs) foreach ($logs as $l) if (count($l['topics']) === 4) $ids[hexdec(substr($l['topics'][3], -12))] = true;
    $ids = array_keys($ids);
    sort($ids);
    $mine = [];
    foreach (array_chunk($ids, 50) as $chunk) {
        $res = rpc(array_map(fn($id) => ['eth_call', [['to' => ARC_CONTRACT, 'data' => '0x6352211e' . pad32(dechex($id))], 'latest']], $chunk));
        foreach ($chunk as $k => $id) if ('0x' . substr((string)$res[$k], -40) === $addr) $mine[] = $id;
    }
    return $mine;
}

function signed_in(): array {
    if (empty($_SESSION['addr'])) out(401, ['error' => 'not signed in']);
    if (time() - ($_SESSION['checked'] ?? 0) > ARC_RECHECK) {
        try { $_SESSION['tokens'] = owned($_SESSION['addr']); $_SESSION['checked'] = time(); }
        catch (Throwable $e) { /* keep the last list if the chain is slow */ }
    }
    return ['address' => $_SESSION['addr'], 'tokens' => $_SESSION['tokens'], 'revealed' => ARC_REVEALED];
}

function board(string $week, int $limit = 50): array {
    $q = db()->prepare('SELECT wallet, cat, MAX(score) AS score, MIN(created) AS t FROM
        (SELECT wallet, cat, score, created FROM runs r WHERE week = ? AND hidden = 0 AND score = (SELECT MAX(score) FROM runs WHERE week = r.week AND wallet = r.wallet AND hidden = 0))
        GROUP BY wallet ORDER BY score DESC, t ASC LIMIT ' . $limit);
    $q->execute([$week]);
    $rows = [];
    foreach ($q->fetchAll(PDO::FETCH_ASSOC) as $i => $r)
        $rows[] = ['rank' => $i + 1, 'wallet' => substr($r['wallet'], 0, 6) . '…' . substr($r['wallet'], -4), 'cat' => $r['cat'], 'score' => (int)$r['score']];
    return $rows;
}

$a = $_GET['a'] ?? '';
try {
    if ($a === 'nonce') {
        $_SESSION['nonce'] = bin2hex(random_bytes(12));
        $_SESSION['nonce_t'] = time();
        out(200, ['message' => "Weird Cats Arcade\n\nSign in to join the weekly Knock It Off board.\nThis is free: no transaction, no gas.\n\nNonce: " . $_SESSION['nonce']]);
    }
    if ($a === 'login') {
        $in = body();
        $addr = strtolower((string)($in['address'] ?? ''));
        $msg = (string)($in['message'] ?? '');
        if (!preg_match('/^0x[0-9a-f]{40}$/', $addr)) out(400, ['error' => 'bad address']);
        $nonce = $_SESSION['nonce'] ?? '';
        if (!$nonce || time() - ($_SESSION['nonce_t'] ?? 0) > 600 || !str_ends_with($msg, 'Nonce: ' . $nonce)) out(400, ['error' => 'expired, try again']);
        unset($_SESSION['nonce']);
        if (recover($msg, (string)($in['signature'] ?? '')) !== $addr) out(403, ['error' => 'signature does not match this wallet']);
        session_regenerate_id(true);
        $_SESSION['addr'] = $addr;
        $_SESSION['tokens'] = owned($addr);
        $_SESSION['checked'] = time();
        out(200, ['address' => $addr, 'tokens' => $_SESSION['tokens'], 'revealed' => ARC_REVEALED]);
    }
    if ($a === 'ping') { [$b] = rpc([['eth_blockNumber', []]]); db(); out(200, ['ok' => true, 'block' => hexdec($b)]); }
    if ($a === 'me') out(200, signed_in());
    if ($a === 'logout') { $_SESSION = []; session_destroy(); out(200, ['ok' => true]); }
    if ($a === 'art') {
        if (!ARC_REVEALED) out(403, ['error' => 'after the reveal']);
        $me = signed_in();
        $id = (int)($_GET['id'] ?? 0);
        if (!in_array($id, $me['tokens'], true)) out(403, ['error' => 'not your cat']);
        $f = $ARC_ART . '/' . $id . '.png';
        if (!is_file($f)) out(404, ['error' => 'art not found']);
        session_write_close();
        header('Content-Type: image/png');
        header('Cache-Control: private, max-age=3600');
        header('Content-Length: ' . filesize($f));
        readfile($f);
        exit;
    }
    if ($a === 'start') {
        $me = signed_in();
        if (!$me['tokens']) out(403, ['error' => 'Hold a Weird Cat to join the board.']);
        $cat = (string)(body()['cat'] ?? '');
        $ok = in_array($cat, ARC_CODEX, true) || (ARC_REVEALED && ctype_digit($cat) && in_array((int)$cat, $me['tokens'], true));
        if (!$ok) out(400, ['error' => 'unknown cat']);
        $q = db()->prepare('SELECT COUNT(*) FROM runs WHERE wallet = ? AND day = ?');
        $q->execute([$me['address'], gmdate('Y-m-d')]);
        if ((int)$q->fetchColumn() >= ARC_DAILY_RUNS) out(429, ['error' => 'Daily limit reached. The board is still yours tomorrow.']);
        $seed = random_int(1, 0xFFFFFFFF);
        $_SESSION['run'] = ['id' => bin2hex(random_bytes(8)), 'seed' => $seed, 'cat' => $cat, 't' => microtime(true)];
        out(200, ['run' => $_SESSION['run']['id'], 'seed' => $seed]);
    }
    if ($a === 'submit') {
        $me = signed_in();
        $in = body();
        $run = $_SESSION['run'] ?? null;
        if (!$run || !hash_equals($run['id'], (string)($in['run'] ?? ''))) out(400, ['error' => 'This run was not started on the board.']);
        unset($_SESSION['run']);
        $taps = array_values(array_unique(array_map('intval', array_slice((array)($in['taps'] ?? []), 0, 40000))));
        sort($taps);
        if ($taps && ($taps[0] < 1 || end($taps) > 120 * 60 * 40)) out(400, ['error' => 'bad run']);
        $res = kio_replay((int)$run['seed'], $taps);
        $elapsed = microtime(true) - $run['t'];
        // a run cannot be played faster than real time (small allowance for network)
        if ($elapsed + 3 < $res['ticks'] / 120 * 0.97) out(400, ['error' => 'Run rejected.']);
        if (!$res['over']) out(400, ['error' => 'Run rejected.']);
        $t = time(); $week = week_key($t);
        db()->prepare('INSERT INTO runs (week, day, wallet, cat, score, knocked, combo, ticks, seed, taps, created) VALUES (?,?,?,?,?,?,?,?,?,?,?)')
            ->execute([$week, gmdate('Y-m-d', $t), $me['address'], $run['cat'], $res['score'], $res['knocked'], $res['bestCombo'], $res['ticks'], $run['seed'], json_encode($taps), $t]);
        $q = db()->prepare('SELECT MAX(score) FROM runs WHERE week = ? AND wallet = ? AND hidden = 0');
        $q->execute([$week, $me['address']]);
        $best = (int)$q->fetchColumn();
        $q = db()->prepare('SELECT COUNT(*) FROM (SELECT wallet, MAX(score) s FROM runs WHERE week = ? AND hidden = 0 GROUP BY wallet) WHERE s > ?');
        $q->execute([$week, $best]);
        out(200, ['score' => $res['score'], 'knocked' => $res['knocked'], 'best' => $best, 'rank' => (int)$q->fetchColumn() + 1]);
    }
    if ($a === 'board') {
        session_write_close();
        $week = (string)($_GET['week'] ?? '');
        if (!preg_match('/^\d{4}-W\d{2}$/', $week)) $week = week_key(time());
        out(200, ['week' => $week, 'ends' => week_end($week), 'rows' => board($week)]);
    }
    out(404, ['error' => 'unknown action']);
} catch (Throwable $e) {
    error_log('arcade: ' . $e->getMessage());
    out(502, ['error' => 'Robinhood Chain did not answer. Try again in a minute.']);
}
