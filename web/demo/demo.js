(() => {
  'use strict';
  const text = document.getElementById('text');
  const status = document.getElementById('status');
  const undo = document.getElementById('undo');
  let previous = null;
  const examples = {
    ru: reunConvert('Привет, мир!'),
    en: reunConvert('Hello, world!'),
    mixed: 'руддщ привет',
  };
  text.value = examples.ru;

  function resize() {
    text.style.height = 'auto';
    text.style.height = `${Math.min(480, Math.max(180, text.scrollHeight + 2))}px`;
  }

  function convertSelection() {
    const start = text.selectionStart;
    const end = text.selectionEnd;
    text.focus({ preventScroll: true });
    if (start === end) {
      status.textContent = text.value ? 'Выделите слово или фрагмент. Чтобы преобразовать весь текст, нажмите «Выделить всё».' : 'Введите текст или выберите пример ниже.';
      return;
    }
    const result = reunConvert(text.value.slice(start, end));
    if (result === text.value.slice(start, end)) {
      status.textContent = 'В выделенном фрагменте нет символов для преобразования.';
      return;
    }
    previous = { value: text.value, start, end, scrollTop: text.scrollTop };
    text.setRangeText(result, start, end, 'select');
    undo.disabled = false;
    resize();
    status.textContent = 'Готово. Выделенный текст преобразован. Повторное нажатие поменяет раскладку ещё раз.';
  }

  document.getElementById('convert').addEventListener('click', convertSelection);
  document.getElementById('select-all').addEventListener('click', () => {
    text.focus();
    text.select();
    status.textContent = text.value ? 'Текст выделен. Нажмите Ctrl + Alt + Space или кнопку преобразования.' : 'Введите текст или выберите пример ниже.';
  });
  text.addEventListener('keydown', event => {
    if (event.isComposing) return;
    if (event.code === 'Space' && event.ctrlKey && event.altKey && !event.shiftKey && !event.metaKey) {
      event.preventDefault();
      if (!event.repeat) convertSelection();
    }
  });
  text.addEventListener('input', () => {
    previous = null;
    undo.disabled = true;
    status.textContent = 'Выделите текст и нажмите Ctrl + Alt + Space.';
    resize();
  });
  undo.addEventListener('click', () => {
    if (!previous) return;
    text.value = previous.value;
    text.focus({ preventScroll: true });
    text.setSelectionRange(previous.start, previous.end);
    resize();
    text.scrollTop = previous.scrollTop;
    previous = null;
    undo.disabled = true;
    status.textContent = 'Предыдущий текст восстановлен.';
  });
  for (const button of document.querySelectorAll('[data-example]')) {
    button.addEventListener('click', () => {
      previous = { value: text.value, start: text.selectionStart, end: text.selectionEnd, scrollTop: text.scrollTop };
      text.value = examples[button.dataset.example];
      text.focus();
      text.select();
      undo.disabled = false;
      resize();
      status.textContent = 'Пример выделен. Нажмите Ctrl + Alt + Space или кнопку преобразования.';
    });
  }
  resize();
})();
