// Copies the latest rig art from a local checkout of the Weird Cursor page.
// node scripts/sync-art.js ../weird-cats-codex-pets/cursor-v2
const fs = require('fs'), path = require('path');
const from = process.argv[2];
if (!from) { console.error('usage: node scripts/sync-art.js <folder with rig.js>'); process.exit(1); }
fs.copyFileSync(path.join(from, 'rig.js'), path.join(__dirname, '..', 'src', 'art', 'rig.js'));
console.log('art/rig.js updated. Run npm run icons if the look changed.');
