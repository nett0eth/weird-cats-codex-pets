// Four first-person completion posts. Keep the text editable in X's composer.
const POSTS = [
  {
    lead: '25 cats. one district. found them all',
    body: "the @weirdcats_nft Codex Pets are out here and i already picked my co-pilot. bet you can't get 25/25. how long's it gonna take you?",
  },
  {
    lead: 'just found all 25 weird cats',
    body: 'pixel Codex Pets from @weirdcats_nft, and some of them are way weirder than they look. go hunt them down. which one would you pick as your co-pilot?',
  },
  {
    lead: 'caught all 25 @weirdcats_nft Codex Pets',
    body: "every weird cat in the district, found. your turn. which one's gonna be your co-pilot?",
  },
  {
    lead: 'found all 25 @weirdcats_nft Codex Pets',
    body: "there's a cat for every kind of weird, and mine's riding shotgun from now on. go find yours. which one are you taking?",
  },
];

export const SHARE_VARIANT_COUNT = POSTS.length;

// Draw again on each action while avoiding the same text twice in a row.
export function pickShareVariant(previous = -1, random = Math.random) {
  const sample = Math.min(0.999999, Math.max(0, random()));
  if (previous < 0 || previous >= POSTS.length) return Math.floor(sample * POSTS.length);
  const choice = Math.floor(sample * (POSTS.length - 1));
  return choice >= previous ? choice + 1 : choice;
}

function formatDuration(seconds) {
  const whole = Math.round(seconds);
  const hours = Math.floor(whole / 3600);
  const minutes = Math.floor((whole % 3600) / 60);
  const remainder = String(whole % 60).padStart(2, '0');
  return hours ? `${hours}:${String(minutes).padStart(2, '0')}:${remainder}` : `${minutes}:${remainder}`;
}

// Every share links the "found all 25" landing, wherever the game runs (live,
// a local preview, a mirror). Its link preview is the 25-cat card, and it sends
// visitors on to the home page. Full https URL: X previews it more reliably.
// Trailing slash: the served address (no redirect hop for link-preview bots).
export const SITE_URL = 'https://weirdcats.xyz/25/';
export function shareableUrl() {
  return SITE_URL;
}

export function buildShareText(variant, { elapsedSeconds = null, url = '' } = {}) {
  const post = POSTS[variant];
  if (!post) throw new RangeError(`Unknown share variant: ${variant}`);
  const time = Number.isFinite(elapsedSeconds) && elapsedSeconds > 0 && elapsedSeconds < 86400
    ? ` in ${formatDuration(elapsedSeconds)}` : '';
  return [`${post.lead}${time} 🐈‍⬛🌈`, '', post.body, ...(url ? ['', url] : [])].join('\n');
}
