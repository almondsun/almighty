const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('notesStore', {
  load: () => ipcRenderer.invoke('notes:load'),
  save: (notes) => ipcRenderer.invoke('notes:save', notes),
});
