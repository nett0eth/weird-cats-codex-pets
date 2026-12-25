// The only bridge between the cat page and the app: no Node access in the page.
const { contextBridge, ipcRenderer } = require('electron');
contextBridge.exposeInMainWorld('desk', {
  init: () => ipcRenderer.invoke('init'),
  size: (w, h) => ipcRenderer.send('size', { w, h }),
  place: (x, y) => ipcRenderer.send('place', { x, y }),
  on: (ch, fn) => { if (['pointer', 'click', 'wheel', 'settings', 'displays'].includes(ch)) ipcRenderer.on(ch, (_e, d) => fn(d)); },
});
