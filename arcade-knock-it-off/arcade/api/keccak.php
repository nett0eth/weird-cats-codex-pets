<?php
// Keccak-256 (Ethereum flavour, 0x01 padding) in pure PHP with 64-bit ints. No extensions needed.
function wc_keccak256(string $msg): string {
    static $RC = null, $ROT = [0,1,62,28,27,36,44,6,55,20,3,10,43,25,39,41,45,15,21,8,18,2,61,56,14];
    if ($RC === null) {
        $RC = [];
        foreach (['0000000000000001','0000000000008082','800000000000808A','8000000080008000','000000000000808B','0000000080000001','8000000080008081','8000000000008009','000000000000008A','0000000000000088','0000000080008009','000000008000000A','000000008000808B','800000000000008B','8000000000008089','8000000000008003','8000000000008002','8000000000000080','000000000000800A','800000008000000A','8000000080008081','8000000000008080','0000000080000001','8000000080008008'] as $h) {
            $RC[] = unpack('J', hex2bin($h))[1];
        }
    }
    $rotl = function (int $x, int $n): int {
        if ($n === 0) return $x;
        $k = 64 - $n;
        return ($x << $n) | (($x >> $k) & (PHP_INT_MAX >> ($k - 1)));
    };
    $rate = 136;
    $msg .= "\x01";
    $msg .= str_repeat("\0", ($rate - strlen($msg) % $rate) % $rate);
    $msg[strlen($msg) - 1] = chr(ord($msg[strlen($msg) - 1]) | 0x80);
    $s = array_fill(0, 25, 0);
    for ($off = 0; $off < strlen($msg); $off += $rate) {
        for ($i = 0; $i < 17; $i++) $s[$i] ^= unpack('P', substr($msg, $off + $i * 8, 8))[1];
        for ($r = 0; $r < 24; $r++) {
            $C = [];
            for ($x = 0; $x < 5; $x++) $C[$x] = $s[$x] ^ $s[$x + 5] ^ $s[$x + 10] ^ $s[$x + 15] ^ $s[$x + 20];
            for ($x = 0; $x < 5; $x++) { $D = $C[($x + 4) % 5] ^ $rotl($C[($x + 1) % 5], 1); for ($y = 0; $y < 25; $y += 5) $s[$y + $x] ^= $D; }
            $B = [];
            for ($x = 0; $x < 5; $x++) for ($y = 0; $y < 5; $y++) $B[$y + 5 * ((2 * $x + 3 * $y) % 5)] = $rotl($s[$x + 5 * $y], $ROT[$x + 5 * $y]);
            for ($y = 0; $y < 25; $y += 5) for ($x = 0; $x < 5; $x++) $s[$y + $x] = $B[$y + $x] ^ ((~$B[$y + ($x + 1) % 5]) & $B[$y + ($x + 2) % 5]);
            $s[0] ^= $RC[$r];
        }
    }
    $out = '';
    for ($i = 0; $i < 4; $i++) $out .= pack('P', $s[$i]);
    return $out;
}
