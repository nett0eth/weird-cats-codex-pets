// Weird Cursor: a pixel Weird Cat that lives on your mouse pointer, all over the computer.
// The cat is drawn in a tiny transparent window that ignores the mouse and floats above
// other windows. It moves with the cat, so it never blocks clicks and costs almost nothing.
const { app, BrowserWindow, Tray, Menu, screen, ipcMain, nativeImage, shell, systemPreferences } = require('electron');
const path = require('path');
const fs = require('fs');

const isMac = process.platform === 'darwin';
const isWin = process.platform === 'win32';
const RELEASES = 'https://github.com/nett0eth/weird-cursor/releases/latest';
const SITE = 'https://weirdcats.xyz';

if (!app.requestSingleInstanceLock()) { app.quit(); process.exit(0); }

// ---------- settings ----------
// the cats come from the art pack, so new art can add or rename cats without code changes
const PACK = JSON.parse(fs.readFileSync(path.join(__dirname, 'art', 'pack.json'), 'utf8'));
const CATS = PACK.cats.map(c => [c.id, c.name]);
const SIZES = [[1, 'Small'], [1.5, 'Medium'], [2, 'Large'], [3, 'Huge']];
const DEFAULTS = { cat: CATS[0][0], scale: 1.5, paused: false, clicks: !isMac, sounds: false };
let settingsFile, settings = { ...DEFAULTS };
function loadSettings() {
  settingsFile = path.join(app.getPath('userData'), 'settings.json');
  try { settings = { ...DEFAULTS, ...JSON.parse(fs.readFileSync(settingsFile, 'utf8')) }; } catch { settings = { ...DEFAULTS }; }
}
function saveSettings() { try { fs.writeFileSync(settingsFile, JSON.stringify(settings, null, 2)); } catch {} }

// ---------- overlay window ----------
const PW = 112, PH = 104; // first guess; the overlay page sends the real art size
let win = null, tray = null, hook = null;
let winSize = { w: 0, h: 0 };

function createOverlay() {
  const sc = settings.scale;
  winSize = { w: Math.ceil(PW * sc), h: Math.ceil(PH * sc) };
  win = new BrowserWindow({
    width: winSize.w, height: winSize.h, x: -10000, y: -10000,
    transparent: true, frame: false, resizable: false, movable: false, minimizable: false, maximizable: false,
    fullscreenable: false, focusable: false, skipTaskbar: true, hasShadow: false, show: false,
    alwaysOnTop: true, backgroundColor: '#00000000', roundedCorners: false,
    type: isMac ? 'panel' : (isWin ? 'toolbar' : undefined),
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true, nodeIntegration: false, sandbox: true,
      backgroundThrottling: false, spellcheck: false,
    },
  });
  win.setIgnoreMouseEvents(true);
  win.setAlwaysOnTop(true, 'screen-saver');
  if (isMac) win.setVisibleOnAllWorkspaces(true, { visibleOnFullScreen: true, skipTransformProcessType: true });
  win.loadFile(path.join(__dirname, 'overlay.html'));
  win.once('ready-to-show', () => { if (!settings.paused) win.showInactive(); });
  win.on('closed', () => { win = null; });
}

function send(ch, data) { if (win && !win.isDestroyed()) win.webContents.send(ch, data); }

// cursor position (screen coordinates, DIP) is read here and pushed to the cat ~60 times a second
let lastPos = { x: 0, y: 0 };
setInterval(() => {
  if (!win || settings.paused) return;
  const p = screen.getCursorScreenPoint();
  if (p.x !== lastPos.x || p.y !== lastPos.y) { lastPos = p; send('pointer', p); }
}, 16);

// keep the cat above everything (some apps steal the top spot)
setInterval(() => { if (win && !settings.paused) { win.setAlwaysOnTop(true, 'screen-saver'); if (isWin) win.moveTop(); } }, 4000);

// the overlay page knows the art size; it sets the window size once and then moves it with the cat
ipcMain.on('size', (_e, { w, h }) => { winSize = { w: Math.ceil(w), h: Math.ceil(h) }; });
ipcMain.on('place', (_e, { x, y }) => {
  if (!win || win.isDestroyed()) return;
  win.setBounds({ x: Math.round(x), y: Math.round(y), width: winSize.w, height: winSize.h });
});
ipcMain.handle('init', () => ({ ...settings, pack: PACK, pointer: screen.getCursorScreenPoint(), displays: screen.getAllDisplays().map(d => d.bounds) }));

// ---------- global clicks and scroll (optional) ----------
function startHook() {
  if (hook || !settings.clicks) return;
  if (isMac && !systemPreferences.isTrustedAccessibilityClient(true)) return; // macOS asks the person first
  try {
    const { uIOhook } = require('uiohook-napi');
    uIOhook.on('mousedown', e => send('click', e.button === 2 ? 'right' : e.button === 3 ? 'middle' : 'left'));
    uIOhook.on('wheel', () => send('wheel'));
    uIOhook.start();
    hook = uIOhook;
  } catch (err) { hook = null; console.error('click reactions unavailable:', err.message); }
}
function stopHook() { if (hook) { try { hook.removeAllListeners(); hook.stop(); } catch {} hook = null; } }

// ---------- tray menu ----------
function trayIcon() {
  const f = isMac ? 'trayTemplate.png' : 'tray.png';
  const img = nativeImage.createFromPath(path.join(__dirname, 'icons', f));
  if (isMac) img.setTemplateImage(true);
  return img;
}
function update(patch) {
  const resize = patch.scale != null && patch.scale !== settings.scale;
  Object.assign(settings, patch); saveSettings();
  if (resize) { const w = win; createOverlay(); if (w) w.destroy(); }
  else send('settings', settings);
  if ('paused' in patch && win) settings.paused ? win.hide() : win.showInactive();
  if ('clicks' in patch) settings.clicks ? startHook() : stopHook();
  buildMenu();
}
function buildMenu() {
  const login = app.getLoginItemSettings();
  const menu = Menu.buildFromTemplate([
    { label: 'Weird Cursor', enabled: false },
    { type: 'separator' },
    { label: 'Cat', submenu: CATS.map(([id, name]) => ({ label: name, type: 'radio', checked: settings.cat === id, click: () => update({ cat: id }) })) },
    { label: 'Size', submenu: SIZES.map(([s, name]) => ({ label: name, type: 'radio', checked: settings.scale === s, click: () => update({ scale: s }) })) },
    { label: 'React to clicks and scroll', type: 'checkbox', checked: settings.clicks, click: m => update({ clicks: m.checked }) },
    { label: 'Hide the cat', type: 'checkbox', checked: settings.paused, click: m => update({ paused: m.checked }) },
    { type: 'separator' },
    { label: 'Start with my computer', type: 'checkbox', checked: login.openAtLogin, enabled: app.isPackaged, click: m => { app.setLoginItemSettings({ openAtLogin: m.checked }); buildMenu(); } },
    { label: 'Check for updates', click: checkUpdates },
    { label: 'weirdcats.xyz', click: () => shell.openExternal(SITE) },
    { type: 'separator' },
    { label: 'Quit', role: 'quit' },
  ]);
  tray.setContextMenu(menu);
}

// ---------- updates ----------
// Windows installs updates by itself. The Mac build is not signed by Apple, so it opens the download page.
function checkUpdates() {
  if (isWin && app.isPackaged) {
    try { require('electron-updater').autoUpdater.checkForUpdatesAndNotify(); return; } catch {}
  }
  shell.openExternal(RELEASES);
}

app.on('second-instance', () => { if (settings.paused) update({ paused: false }); });
app.on('window-all-closed', e => e.preventDefault());
app.on('will-quit', stopHook);

app.whenReady().then(() => {
  if (isMac && app.dock) app.dock.hide();
  loadSettings();
  if (!CATS.some(([id]) => id === settings.cat)) settings.cat = CATS[0][0];
  if (app.isPackaged && !settings.firstRunDone) { app.setLoginItemSettings({ openAtLogin: true }); settings.firstRunDone = true; saveSettings(); }
  tray = new Tray(trayIcon());
  tray.setToolTip('Weird Cursor');
  buildMenu();
  if (isWin) tray.on('click', () => tray.popUpContextMenu());
  const displaysChanged = () => send('displays', screen.getAllDisplays().map(d => d.bounds));
  ['display-added', 'display-removed', 'display-metrics-changed'].forEach(ev => screen.on(ev, displaysChanged));
  createOverlay();
  startHook();
  if (isWin && app.isPackaged) { try { require('electron-updater').autoUpdater.checkForUpdatesAndNotify(); } catch {} }
});
