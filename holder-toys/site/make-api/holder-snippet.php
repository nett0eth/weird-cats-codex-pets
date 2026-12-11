    // ---- holder toys (District + Plush pages): per-token files, only for tokens this wallet holds ----
    //   ?a=h&k=atlas|pet|strip|plush|plushpet&id=N      ?a=h&k=rig&id=N&f=meta.json|base.webp  (also /make/api/rig/N/<f>)
    if ($a === 'h') {
        $me = signed_in();
        $id = (int)($_GET['id'] ?? 0);
        if (!in_array($id, $me['tokens'], true)) out(403, ['error' => 'not your cat']);
        $k = (string)($_GET['k'] ?? '');
        $H = $MK_ART . '/holder';
        $map = [
            'atlas'    => ["$H/pet/$id.webp", 'image/webp', null],
            'pet'      => ["$H/pet/$id.zip", 'application/zip', "weird-cats-nft-$id.zip"],
            'strip'    => ["$H/strip/$id.webp", 'image/webp', null],
            'plush'    => ["$H/plush/$id.png", 'image/png', "weird-cat-$id-plush.png"],
            'plushpet' => ["$H/plushpet/$id.zip", 'application/zip', "weird-cats-plush-nft-$id.zip"],
        ];
        if ($k === 'rig') {
            $f = (string)($_GET['f'] ?? '');
            if ($f === 'meta.json') $map['rig'] = ["$H/rig/$id/meta.json", 'application/json', null];
            elseif ($f === 'base.webp') $map['rig'] = ["$H/rig/$id/base.webp", 'image/webp', null];
        }
        if (!isset($map[$k])) out(400, ['error' => 'bad kind']);
        [$f, $type, $name] = $map[$k];
        if (!is_file($f)) out(404, ['error' => 'not ready yet']);
        session_write_close();
        header('Content-Type: ' . $type);
        header('Cache-Control: private, max-age=3600');
        header('Content-Length: ' . filesize($f));
        if ($name) header('Content-Disposition: attachment; filename="' . $name . '"');
        readfile($f);
        exit;
    }
