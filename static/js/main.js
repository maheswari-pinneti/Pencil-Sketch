const fileInput = document.getElementById('file-input');
const selectBtn = document.getElementById('select-btn');
const dropzone = document.getElementById('dropzone');
const processBtn = document.getElementById('process-btn');
const originalImg = document.getElementById('preview-original');
const sketchImg = document.getElementById('preview-sketch');
const downloadLink = document.getElementById('download-link');

const blur = document.getElementById('blur');
const blurVal = document.getElementById('blur-val');
const strength = document.getElementById('strength');
const strengthVal = document.getElementById('strength-val');

let currentFile = null;

function setEnabled(el, enabled) {
  el.disabled = !enabled;
}

selectBtn.addEventListener('click', () => fileInput.click());
fileInput.addEventListener('change', (e) => {
  const file = e.target.files[0];
  if (file) handleFile(file);
});

['dragenter', 'dragover'].forEach(evt => {
  dropzone.addEventListener(evt, (e) => {
    e.preventDefault();
    e.stopPropagation();
    dropzone.classList.add('dragover');
  });
});
['dragleave', 'drop'].forEach(evt => {
  dropzone.addEventListener(evt, (e) => {
    e.preventDefault();
    e.stopPropagation();
    dropzone.classList.remove('dragover');
  });
});
dropzone.addEventListener('drop', (e) => {
  const file = e.dataTransfer.files[0];
  if (file) handleFile(file);
});

function handleFile(file) {
  currentFile = file;
  const reader = new FileReader();
  reader.onload = () => {
    originalImg.src = reader.result;
    setEnabled(processBtn, true);
    sketchImg.src = '';
    downloadLink.classList.add('hidden');
  };
  reader.readAsDataURL(file);
}

blur.addEventListener('input', () => blurVal.textContent = blur.value);
strength.addEventListener('input', () => strengthVal.textContent = strength.value);

processBtn.addEventListener('click', async () => {
  if (!currentFile) return;
  setEnabled(processBtn, false);
  processBtn.textContent = 'Processing...';

  const form = new FormData();
  form.append('image', currentFile);
  form.append('blur', blur.value);
  form.append('strength', strength.value);

  try {
    const res = await fetch('/api/sketch', {
      method: 'POST',
      body: form
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.error || 'Processing failed');
    }
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    sketchImg.src = url;
    downloadLink.href = url;
    downloadLink.classList.remove('hidden');
  } catch (e) {
    alert(e.message);
  } finally {
    setEnabled(processBtn, true);
    processBtn.textContent = 'Make Sketch';
  }
});
