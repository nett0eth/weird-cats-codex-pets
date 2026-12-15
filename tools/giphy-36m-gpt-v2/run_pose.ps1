param([Parameter(Mandatory)][string]$Id, [Parameter(Mandatory)][string]$Src, [Parameter(Mandatory)][string]$Change)
$root = "D:\Downloads\WeirdCats_36M_v2"
$dir = Join-Path $root "pose_$Id"
New-Item -ItemType Directory -Force $dir | Out-Null
$prompt = @"
Your task: Weird Cats 36M+ milestone GIF "ALL ON 36", extra animation pose "$Id" (the 4 keyframes are approved by the client).
First read $root\_shared\SPEC.md and follow it exactly, especially the Character rules, CANON LOCK and palette.
Make ONE image: a GPT IMAGE EDIT of $root\$Src (attach it plus $root\_shared\canon_6.png and $root\_shared\canon_2.png as references).
Keep EVERYTHING identical (scene, camera, wheel, table, board and its number, both cats in the same places at the same size and pixel size) and ONLY change: $Change
Then add the auras in code exactly like the keyframes (Radioactive on the left cat, Electric on the right cat, 1 art pixel, mask from each cat's own outline, no fill-holes).
Save pose_$Id.png (with auras, 1024x1024) and pose_${Id}_noaura.png, plus a short NOTES.md (Portuguese) with the canon check. Reject drifted images and redo.
Your working folder (the only place you write): $dir
Work autonomously to completion; do not ask questions.
"@
$OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$prompt | codex exec -m gpt-6.3-astra -c model_provider=openai -c windows.sandbox=unelevated -c model_reasoning_effort=xhigh -s workspace-write --skip-git-repo-check `
  -C $dir --add-dir $dir --add-dir "$root\_shared" --add-dir "$root\kf1" --add-dir "$root\kf2" --add-dir "$root\kf3" --add-dir "$root\kf4" -o "$dir\codex_last_message.txt" - *> "$dir\codex_log.txt"
"exit $LASTEXITCODE" | Out-File -Append "$dir\codex_log.txt"
