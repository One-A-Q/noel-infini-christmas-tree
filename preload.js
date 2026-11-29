const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('noelBridge', {
  pickDir: () => ipcRenderer.invoke('pick-dir'),
  writeFile: (dirPath, name, buffer) => ipcRenderer.invoke('write-file', dirPath, name, buffer)
});

// Chromium 的 File System Access API 在部分 Electron 版本不可用，
// 这里用原生目录对话框 + Node 写文件补齐同样的接口，页面代码无需改动。
if (typeof window.showDirectoryPicker !== 'function') {
  window.showDirectoryPicker = async function () {
    const dir = await window.noelBridge.pickDir();
    if (!dir) {
      const e = new Error('用户取消选择目录');
      e.name = 'AbortError';
      throw e;
    }
    return {
      name: dir.name,
      queryPermission: async () => 'granted',
      requestPermission: async () => 'granted',
      getFileHandle: async (name) => ({
        createWritable: async () => ({
          write: async (blob) => {
            const buf = await blob.arrayBuffer();
            await window.noelBridge.writeFile(dir.path, name, buf);
          },
          close: async () => {}
        })
      })
    };
  };
}
