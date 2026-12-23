const form = document.getElementById('form');
const input = document.getElementById('note');
const message = document.getElementById('message');
const count = document.getElementById('count');
const list = document.getElementById('list');
let notes = [];

function render() {
  list.replaceChildren(...notes.map((text, i) => {
    const item = document.createElement('li');
    const span = document.createElement('span');
    span.textContent = text + ' ';
    const remove = document.createElement('button');
    remove.type = 'button';
    remove.textContent = 'Delete ' + text;
    remove.addEventListener('click', () => {
      notes.splice(i, 1);
      change();
    });
    item.append(span, remove);
    return item;
  }));
  count.textContent = `Notes: ${notes.length}`;
}

async function change() {
  render();
  await window.notesStore.save(notes);
}

form.addEventListener('submit', (event) => {
  event.preventDefault();
  const text = input.value.trim();
  if (!text) {
    message.textContent = 'Note is empty';
    return;
  }
  message.textContent = '';
  notes.push(text);
  input.value = '';
  change();
});

window.notesStore.load().then((loaded) => {
  notes = loaded;
  render();
});
