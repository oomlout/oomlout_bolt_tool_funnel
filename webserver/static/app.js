const schemas = JSON.parse(document.querySelector('#schemas').textContent);
const token = document.querySelector('meta[name="csrf-token"]').content;
const buildButton = document.querySelector('#build'), buildStatus = document.querySelector('#build-status');
async function generateModels(onStatus) {
  let response = await fetch('/api/build', {method:'POST', headers:{'X-CSRF-Token':token}});
  let data = await response.json(); if (!response.ok) throw new Error(data.error || 'Generation failed');
  while (data.state === 'running') {
    onStatus(data.message);
    await new Promise(resolve => setTimeout(resolve, 1000));
    response = await fetch('/api/build');
    if (!response.ok) throw new Error('Could not check generation status');
    data = await response.json();
  }
  if (data.state !== 'done') throw new Error(data.message || 'Generation failed');
}
buildButton.addEventListener('click', async () => {
  buildButton.disabled = true;
  try { await generateModels(message => buildStatus.textContent = message); buildStatus.textContent = 'Models, drawings and documentation generated. Reload to see new previews.'; }
  catch (error) { buildStatus.textContent = error.message; }
  finally { buildButton.disabled = false; }
});
const icon = (path) => `<svg aria-hidden="true" viewBox="0 0 24 24"><path d="${path}"/></svg>`;
const check = icon('M20 6 9 17l-5-5');
const cross = icon('M18 6 6 18M6 6l12 12');
document.querySelectorAll('.inline').forEach(box => {
  const view = box.querySelector('.value'), status = box.querySelector('.status');
  view.addEventListener('click', () => {
    if (box.querySelector('input')) return;
    view.hidden = true;
    const editor = document.createElement('span'); editor.className = 'editor';
    const input = document.createElement('input'); input.type = box.dataset.kind === 'text' ? 'text' : 'number'; if (input.type === 'number') input.step = 'any'; input.value = box.dataset.value; input.setAttribute('aria-label', box.dataset.field.replaceAll('_', ' '));
    const save = document.createElement('button'); save.type = 'button'; save.className = 'save'; save.setAttribute('aria-label', 'Save'); save.innerHTML = check;
    const cancel = document.createElement('button'); cancel.type = 'button'; cancel.setAttribute('aria-label', 'Cancel'); cancel.innerHTML = cross;
    editor.append(input, save, cancel); box.insertBefore(editor, status); input.focus(); input.select(); status.textContent = '';
    const close = () => { editor.remove(); view.hidden = false; view.focus(); };
    cancel.onclick = close;
    const commit = async () => {
      if ((input.type === 'number' && !input.value) || !input.checkValidity()) { status.textContent = 'Enter a valid value'; return; }
      save.disabled = cancel.disabled = input.disabled = true; status.textContent = 'Saving…';
      try {
        const response = await fetch('/api/funnels/' + encodeURIComponent(box.dataset.name), {method:'PATCH', headers:{'Content-Type':'application/json','X-CSRF-Token':token}, body:JSON.stringify({field:box.dataset.field,value:input.type === 'number' ? Number(input.value) : input.value.trim()})});
        const data = await response.json(); if (!response.ok) throw new Error(data.error || 'Save failed');
        box.dataset.value = data[box.dataset.field] ?? ''; view.querySelector('span').textContent = data[box.dataset.field] || (input.type === 'text' ? 'Add a name' : data[box.dataset.field]); const card = box.closest('.card'); card.querySelector('h3').textContent = data.part_id.replaceAll('_', ' '); const derivedFlare = card.querySelector('[data-derived-flare]'); if (derivedFlare) derivedFlare.textContent = data.flare; close(); status.textContent = 'Saved';
      } catch (error) { status.textContent = error.message; save.disabled = cancel.disabled = input.disabled = false; input.focus(); }
    };
    save.onclick = commit; input.onkeydown = e => { if (e.key === 'Enter') { e.preventDefault(); commit(); } if (e.key === 'Escape') close(); };
  });
});
const form = document.querySelector('#create-form'), fields = document.querySelector('#fields');
function showFields() {
  fields.replaceChildren();
  Object.entries(schemas[form.elements.type.value]).forEach(([key, value]) => {
    if (form.elements.type.value === 'gridfinity' && key === 'flare') return;
    const label = document.createElement('label'); label.textContent = key.replaceAll('_', ' ');
    const input = document.createElement('input'); input.type = 'number'; input.step = 'any'; input.required = true; input.name = key; input.value = value; label.append(input); fields.append(label);
  });
}
form.elements.type.addEventListener('change', showFields); showFields();
form.addEventListener('submit', async e => {
  e.preventDefault(); const status = form.querySelector('.form-status'); status.textContent = 'Saving…';
  const data = {name:form.elements.name.value, type:form.elements.type.value, taxonomy_name:form.elements.taxonomy_name.value.trim()};
  Object.keys(schemas[data.type]).forEach(key => { if (data.type !== 'gridfinity' || key !== 'flare') data[key] = Number(form.elements[key].value); });
  let saved = false;
  const submit = form.querySelector('button[type=submit]'); submit.disabled = true;
  try {
    const response = await fetch('/api/funnels', {method:'POST',headers:{'Content-Type':'application/json','X-CSRF-Token':token},body:JSON.stringify(data)});
    const result = await response.json(); if (!response.ok) throw new Error(result.error || 'Save failed');
    saved = true;
    await generateModels(message => status.textContent = `Saved. ${message}`);
    location.reload();
  } catch (error) {
    status.textContent = saved ? `Saved, but generation failed: ${error.message}. Use Generate models to retry.` : error.message;
  } finally { submit.disabled = false; }
});
