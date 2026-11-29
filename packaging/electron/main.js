const { app, BrowserWindow, ipcMain, dialog } = require('electron');
const fs = require('fs');
const path = require('path');

const hidden = process.env.NOEL_HIDDEN === '1';

function createWindow() {
  const win = new BrowserWindow({
    width: 1280,
    height: 800,
    show: !hidden,
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true,
      nodeIntegration: false,
      webSecurity: true
    }
  });
  win.loadFile(path.join(__dirname, 'app', 'noel-infini.html'));
  if (!hidden) win.once('ready-to-show', () => win.show());
}

app.whenReady().then(() => {
  ipcMain.handle('pick-dir', async () => {
    const r = await dialog.showOpenDialog({ properties: ['openDirectory'] });
    if (r.canceled || !r.filePaths.length) return null;
    const p = r.filePaths[0];
    return { path: p, name: path.basename(p) };
  });

  ipcMain.handle('write-file', async (_event, dirPath, name, buffer) => {
    await fs.promises.writeFile(path.join(dirPath, name), Buffer.from(buffer));
    return true;
  });

  createWindow();
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') app.quit();
});
