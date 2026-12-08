<?php
// Knock It Off rules, line for line the same as sim.js. Used to replay a run from its seed and tap ticks.
declare(strict_types=1);

const KIO_TICK = 1 / 120;
const KIO_ZONE_X = 286, KIO_ZONE_W = 34, KIO_ARRIVE = 336, KIO_COOL = 0.16;
const KIO_ITEM = ['mug' => [10, 11], 'plant' => [15, 12], 'phone' => [20, 8], 'glass' => [25, 9], 'duck' => [10, 11],
    'wallet' => [30, 10], 'globe' => [40, 11], 'ticket' => [50, 14], 'cuke' => [0, 14]];
const KIO_NORMAL = ['mug', 'plant', 'phone', 'glass', 'duck', 'wallet', 'globe'];

final class KioRng {
    private int $x;
    public function __construct(int $seed) { $this->x = ($seed & 0xFFFFFFFF) ?: 0x9e3779b9; }
    public function next(): float {
        $x = $this->x;
        $x ^= ($x << 13) & 0xFFFFFFFF;
        $x ^= $x >> 17;
        $x ^= ($x << 5) & 0xFFFFFFFF;
        $this->x = $x & 0xFFFFFFFF;
        return $this->x / 4294967296;
    }
}

/**
 * Replays a run. $taps = sorted unique tick numbers (1-based) on which the player tapped.
 * Returns score, knocked, bestCombo, ticks (when the 9th life was lost) and over (true if the run ended).
 */
function kio_replay(int $seed, array $taps, int $maxTicks = 120 * 60 * 30): array {
    $r = new KioRng($seed);
    $tick = 0; $score = 0; $lives = 9; $combo = 0; $mult = 1; $best = 0; $knocked = 0;
    $speed = 150.0; $items = []; $spawnIn = 0.6; $cool = 0.0; $count = 0; $over = false;
    $tapSet = array_flip($taps);
    $lastTap = $taps ? max($taps) : 0;
    $width = fn(string $k): int => (KIO_ITEM[$k][1] + 2) * 5;
    while (!$over && $tick < $maxTicks) {
        $tick++;
        $cool -= KIO_TICK;
        if (isset($tapSet[$tick]) && !($cool > 0)) {
            $cool = KIO_COOL;
            $bi = -1; $bd = 1e9; $zc = KIO_ZONE_X + KIO_ZONE_W / 2;
            foreach ($items as $i => $o) { $d = abs($o['x'] + $o['w'] / 2 - $zc); if ($d <= KIO_ZONE_W / 2 + $o['w'] / 2 && $d < $bd) { $bd = $d; $bi = $i; } }
            if ($bi < 0) { $combo = 0; $mult = 1; }
            else {
                $o = $items[$bi];
                array_splice($items, $bi, 1);
                if ($o['k'] === 'ticket' || $o['k'] === 'cuke') {
                    $lives--; $combo = 0; $mult = 1;
                    if ($lives <= 0) { $over = true; break; }
                } else {
                    $perfect = $bd < 9;
                    $combo++; if ($combo > $best) $best = $combo;
                    $mult = min(5, 1 + intdiv($combo, 5));
                    $score += KIO_ITEM[$o['k']][0] * ($perfect ? 2 : 1) * $mult;
                    $knocked++;
                    $speed = min(440, 150 + $knocked * 6.5);
                }
            }
        }
        $spawnIn -= KIO_TICK;
        if ($spawnIn <= 0) {
            $v = $r->next();
            if ($count > 4 && $v < 0.09) $k = 'ticket';
            elseif ($count > 8 && $v < 0.17) $k = 'cuke';
            else $k = KIO_NORMAL[(int)floor($r->next() * min(count(KIO_NORMAL), 3 + $count / 6))];
            $w = $width($k);
            $items[] = ['k' => $k, 'w' => $w, 'x' => (float)-$w];
            $count++;
            $gap = max(105, 240 - $count * 2.2) + $r->next() * 120;
            $spawnIn = $gap / $speed;
        }
        $keep = [];
        foreach ($items as $o) {
            $o['x'] += $speed * KIO_TICK;
            if ($o['x'] + $o['w'] / 2 > KIO_ARRIVE) {
                if ($o['k'] === 'ticket') $score += 50 * $mult;
                elseif ($o['k'] !== 'cuke') {
                    $lives--; $combo = 0; $mult = 1;
                    if ($lives <= 0) { $over = true; $keep = []; break; }
                }
            } else $keep[] = $o;
        }
        $items = $keep;
        // no taps left and nothing can change the outcome except more lost lives: keep simulating until the end
        if ($tick > $lastTap + 120 * 60) break;
    }
    return ['score' => $score, 'knocked' => $knocked, 'bestCombo' => $best, 'ticks' => $tick, 'over' => $over];
}
