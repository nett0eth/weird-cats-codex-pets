<?php
// Weird Cats makers: is this address a holder? Reads balanceOf on Robinhood Chain. No keys, read only.
header('Content-Type: application/json');
header('Cache-Control: no-store');
const CONTRACT = '0x2e93dfa01ad019f84ba501f2f17d9a9ec3a9b248';
const RPC = 'https://rpc.mainnet.chain.robinhood.com';
$in = json_decode(file_get_contents('php://input'), true);
$addr = strtolower(trim($in['address'] ?? ($_GET['address'] ?? '')));
if (!preg_match('/^0x[0-9a-f]{40}$/', $addr)) { http_response_code(400); echo json_encode(['error' => 'bad address']); exit; }
$cacheDir = sys_get_temp_dir() . '/wc-makers';
@mkdir($cacheDir, 0700, true);
$cf = "$cacheDir/$addr.json";
if (is_file($cf) && time() - filemtime($cf) < 300) { echo file_get_contents($cf); exit; }
$data = '0x70a08231' . str_pad(substr($addr, 2), 64, '0', STR_PAD_LEFT);
$body = json_encode(['jsonrpc' => '2.0', 'id' => 1, 'method' => 'eth_call', 'params' => [['to' => CONTRACT, 'data' => $data], 'latest']]);
$ch = curl_init(RPC);
curl_setopt_array($ch, [CURLOPT_POST => true, CURLOPT_POSTFIELDS => $body, CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 8, CURLOPT_HTTPHEADER => ['Content-Type: application/json']]);
$res = curl_exec($ch); $code = curl_getinfo($ch, CURLINFO_HTTP_CODE); curl_close($ch);
$j = $res ? json_decode($res, true) : null;
if ($code !== 200 || !isset($j['result'])) { http_response_code(502); echo json_encode(['error' => 'rpc']); exit; }
$out = json_encode(['address' => $addr, 'count' => hexdec(substr($j['result'], -16))]);
file_put_contents($cf, $out);
echo $out;
