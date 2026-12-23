const { app, BrowserWindow, ipcMain } = require('electron');
const fs = require('fs');
const path = require('path');

const file = path.join(__dirname, 'notes.json');

function load() {
  try {
    const notes = JSON.parse(fs.readFileSync(file, 'utf8'));
    return Array.isArray(notes) ? notes.map(String) : [];
  } catch {
    return [];
  }
}

function save(notes) {
  fs.writeFileSync(file + '.tmp', JSON.stringify(notes, null, 2));
  fs.renameSync(file + '.tmp', file);
}

ipcMain.handle('notes:load', () => load());
ipcMain.handle('notes:save', (_event, notes) => save(notes.map(String)));

app.whenReady().then(() => {
  const win = new BrowserWindow({
    width: 480,
    height: 600,
    title: 'Notes',
    webPreferences: { preload: path.join(__dirname, 'preload.js') },
  });
  win.loadFile('index.html');
});

app.on('window-all-closed', () => app.quit());
