<?php
// Weird Cats makers API (holders only).
//   GET  ?a=nonce            -> { message }            message the wallet signs (personal_sign, no gas)
//   POST ?a=login {address, signature} -> { address, tokens:[ids] }
//   GET  ?a=me               -> { address, tokens } or 401
//   GET  ?a=logout
//   GET  ?a=art&id=N         -> PNG of token N, only if the signed-in wallet owns it
// The signature is checked with the ecrecover precompile (0x01) through the Robinhood Chain RPC,
// ownership with Transfer logs + ownerOf on the contract. Art lives in a folder the web server never serves.
declare(strict_types=1);
require __DIR__ . '/keccak.php';

define('MK_RPC', getenv('WC_MAKERS_RPC') ?: 'https://rpc.mainnet.chain.robinhood.com');
const MK_CONTRACT = '0x2e93dfa01ad019f84ba501f2f17d9a9ec3a9b248';
const MK_FROM_BLOCK = 129001106;      // first block with logs from the contract (mint day)
const MK_LOG_SPAN = 9000000;          // RPC allows up to 10M blocks per getLogs
const MK_TRANSFER = '0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef';
const MK_RECHECK = 600;               // seconds before ownership is read again
$MK_ART = getenv('WC_MAKERS_ART') ?: dirname(__DIR__) . '/_art';   // 1.png .. 1011.png

session_name('wcmk');
session_set_cookie_params(['lifetime' => 0, 'path' => '/', 'secure' => !empty($_SERVER['HTTPS']), 'httponly' => true, 'samesite' => 'Lax']);
session_start();

function out(int $code, array $body): void {
    http_response_code($code);
    header('Content-Type: application/json');
    header('Cache-Control: no-store');
    echo json_encode($body);
    exit;
}

function rpc(array $calls): array {
    // $calls = [[method, params], ...] sent as one JSON-RPC batch; returns results in order
    $batch = [];
    foreach ($calls as $i => [$m, $p]) $batch[] = ['jsonrpc' => '2.0', 'id' => $i, 'method' => $m, 'params' => $p];
    $ch = curl_init(MK_RPC);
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
        if (!isset($byId[$i]) || isset($byId[$i]['error'])) throw new RuntimeException('rpc error ' . json_encode($byId[$i]['error'] ?? null));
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
    for ($b = MK_FROM_BLOCK; $b <= $head; $b += MK_LOG_SPAN + 1) {
        $calls[] = ['eth_getLogs', [['address' => MK_CONTRACT, 'fromBlock' => '0x' . dechex($b),
            'toBlock' => '0x' . dechex(min($head, $b + MK_LOG_SPAN)), 'topics' => [MK_TRANSFER, null, $topic]]]];
    }
    $ids = [];
    foreach (rpc($calls) as $logs) foreach ($logs as $l) if (count($l['topics']) === 4) $ids[hexdec(substr($l['topics'][3], -12))] = true;
    $ids = array_keys($ids);
    sort($ids);
    // keep only tokens this wallet still owns
    $mine = [];
    foreach (array_chunk($ids, 50) as $chunk) {
        $res = rpc(array_map(fn($id) => ['eth_call', [['to' => MK_CONTRACT, 'data' => '0x6352211e' . pad32(dechex($id))], 'latest']], $chunk));
        foreach ($chunk as $k => $id) if ('0x' . substr((string)$res[$k], -40) === $addr) $mine[] = $id;
    }
    return $mine;
}

function signed_in(): array {
    if (empty($_SESSION['addr'])) out(401, ['error' => 'not signed in']);
    if (time() - ($_SESSION['checked'] ?? 0) > MK_RECHECK) {
        try { $_SESSION['tokens'] = owned($_SESSION['addr']); $_SESSION['checked'] = time(); }
        catch (Throwable $e) { /* keep the last list if the chain is slow */ }
    }
    return ['address' => $_SESSION['addr'], 'tokens' => $_SESSION['tokens']];
}

$a = $_GET['a'] ?? '';
try {
    if ($a === 'nonce') {
        $_SESSION['nonce'] = bin2hex(random_bytes(12));
        $_SESSION['nonce_t'] = time();
        out(200, ['message' => "Weird Cats Makers\n\nSign in to open the GIF Maker and PFP Maker.\nThis is free: no transaction, no gas.\n\nNonce: " . $_SESSION['nonce']]);
    }
    if ($a === 'login') {
        $in = json_decode((string)file_get_contents('php://input'), true) ?: [];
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
        out(200, ['address' => $addr, 'tokens' => $_SESSION['tokens']]);
    }
    if ($a === 'ping') { [$b] = rpc([['eth_blockNumber', []]]); out(200, ['ok' => true, 'block' => hexdec($b)]); }
    if ($a === 'me') out(200, signed_in());
    if ($a === 'logout') { $_SESSION = []; session_destroy(); out(200, ['ok' => true]); }
    if ($a === 'art') {
        $me = signed_in();
        $id = (int)($_GET['id'] ?? 0);
        if (!in_array($id, $me['tokens'], true)) out(403, ['error' => 'not your cat']);
        $f = $MK_ART . '/' . $id . '.png';
        if (!is_file($f)) out(404, ['error' => 'art not found']);
        session_write_close();
        header('Content-Type: image/png');
        header('Cache-Control: private, max-age=3600');
        header('Content-Length: ' . filesize($f));
        readfile($f);
        exit;
    }
    out(404, ['error' => 'unknown action']);
} catch (Throwable $e) {
    error_log('makers: ' . $e->getMessage());
    out(502, ['error' => 'Robinhood Chain did not answer. Try again in a minute.']);
}
