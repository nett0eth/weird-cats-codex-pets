param([Parameter(Mandatory)][string]$Kf)
$root = "D:\Downloads\WeirdCats_36M_v2"
$dir = Join-Path $root "kf$Kf"
New-Item -ItemType Directory -Force $dir | Out-Null
if ($Kf -eq "1") {
  $task = "Make scene_bg.png, composite_base.png and keyframe KF1 (FLICK) as kf_1.png."
} else {
  $task = "KF1 is done and approved: $root\kf1\kf_1_clean_noaura.png (art without auras) and $root\kf1\kf_1.png (with auras), scene $root\kf1\scene_bg.png. Make keyframe KF$Kf as kf_$Kf.png: a GPT IMAGE EDIT of kf_1_clean_noaura.png (same scene, same camera, same cats in the same places) with both canon PNGs attached, then add the auras in code. Keep the wheel, table, board frame and wall identical to KF1."
}
$prompt = @"
Your task: Weird Cats 36M+ milestone GIF "ALL ON 36", keyframe KF$Kf (keyframes only, no animation).
First read $root\_shared\SPEC.md and follow it exactly, especially the Character rules and CANON LOCK.
$task
Also save kf_${Kf}_clean_noaura.png (the same art before the auras are added).
Your working folder (the only place you write): $dir
Work autonomously to completion; do not ask questions.
"@
$OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$prompt | codex exec -m gpt-6.3-astra -c model_provider=openai -c windows.sandbox=unelevated -c model_reasoning_effort=xhigh -s workspace-write --skip-git-repo-check `
  -C $dir --add-dir $dir --add-dir "$root\_shared" --add-dir "$root\kf1" -o "$dir\codex_last_message.txt" - *> "$dir\codex_log.txt"
"exit $LASTEXITCODE" | Out-File -Append "$dir\codex_log.txt"
