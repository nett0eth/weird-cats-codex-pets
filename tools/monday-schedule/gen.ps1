param([string]$n)
$root = "D:\Claude Code\weirdcats-monday-schedule"
$log = "$root\gen\$n.log"
$refs = @(); foreach ($l in Get-Content "$root\prompts\$n.refs") { if ($l.Trim()) { $refs += '-i'; $refs += $l.Trim() } }
Get-Content "$root\prompts\$n.txt" -Raw | codex exec -s workspace-write --skip-git-repo-check -c model_reasoning_effort="xhigh" -c model_provider="openai" -c model="gpt-6-astra" @refs - *> $log
$sid = (Select-String -Path $log -Pattern 'session id: (\S+)').Matches[0].Groups[1].Value
$img = $null
foreach ($d in @("D:\Codex\generated_images\$sid", "$env:USERPROFILE\.codex\generated_images\$sid")) { if (-not $img) { $img = Get-ChildItem $d -Filter *.png -ErrorAction SilentlyContinue | Select-Object -First 1 } }
if ($img) { Copy-Item $img.FullName "$root\gen\$n.png"; "OK $n" } else { "FAIL $n ($sid)" }





