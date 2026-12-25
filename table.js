const artwork = document.querySelector('.art');
const canvas = artwork.querySelector('canvas');
const toggle = artwork.querySelector('.show-table');
const actions = artwork.querySelector('.table-buttons');
const status = artwork.querySelector('.model-status');
const choices = document.querySelectorAll('[name="route"]');
let render;

function update() {
  const mode = document.querySelector('[name="route"]:checked').id;
  for (const button of actions.querySelectorAll('[data-route]')) {
    button.setAttribute('aria-pressed', String(button.dataset.route === mode));
  }
  if (!canvas.hidden) render?.(mode);
}

for (const choice of choices) choice.addEventListener('change', update);
actions.addEventListener('click', event => {
  const button = event.target.closest('[data-route]');
  if (!button) return;
  document.getElementById(button.dataset.route).checked = true;
  update();
});

toggle.hidden = false;
toggle.addEventListener('click', async () => {
  if (!canvas.hidden) {
    canvas.hidden = true;
    actions.hidden = true;
    toggle.setAttribute('aria-pressed', 'false');
    toggle.textContent = 'See the table in 3D';
    return;
  }
  toggle.disabled = true;
  status.textContent = 'Loading the tabletop…';
  try {
    if (!render) {
      const { mount } = await import('./assets/viewer.js');
      render = await mount(canvas);
    }
    canvas.hidden = false;
    actions.hidden = false;
    toggle.setAttribute('aria-pressed', 'true');
    toggle.textContent = 'Show the illustration';
    toggle.disabled = false;
    status.textContent = '';
    update();
  } catch {
    status.textContent = '3D couldn’t load. The visit options and illustration are still available.';
    toggle.textContent = '3D unavailable';
  }
});
