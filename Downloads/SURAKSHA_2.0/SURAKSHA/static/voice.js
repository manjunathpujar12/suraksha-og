'use strict';
document.documentElement.classList.add('js');
const state = document.querySelector('#voice-state');
const locales = {en:'en-IN',kn:'kn-IN',hi:'hi-IN'};
const lang = document.documentElement.lang;
let recognition, review;
let cancelAuto = () => {};
function notice(key, busy=false) {
  state.textContent = state.dataset[key] || '';
  state.classList.toggle('busy', busy);
}
function stop() {
  cancelAuto();
  document.querySelectorAll('[data-mic]').forEach(b => b.classList.toggle('is-listening', false));
  if (recognition) {
    recognition.onresult = recognition.onend = recognition.onerror = null;
    recognition.abort();
    recognition = null;
  }
  window.speechSynthesis?.cancel();
  review?.remove();
  review = null;
}
function numericDigits(value) {
  return value.replace(/[೦-೯०-९]/g, c => String(c.charCodeAt(0) - (c >= '೦' ? 0x0ce6 : 0x0966)));
}
function confirmWords(target, words, button) {
  notice('');
  if (['name','age','budget'].includes(target.id)) {
    target.value = target.id === 'name' ? words : numericDigits(words.trim());
    target.dispatchEvent(new Event('input',{bubbles:true}));
    target.focus();
    return;
  }
  review = document.createElement('div');
  review.className = 'voice-review';
  const label = document.createElement('label');
  label.textContent = state.dataset.heard;
  const input = document.createElement('input');
  input.value = words;
  input.addEventListener?.('keydown', event => { if (event.key === 'Enter') { event.preventDefault(); confirm.click(); } });
  label.append(input);
  const confirm = document.createElement('button');
  confirm.type = 'button';
  confirm.textContent = document.body.dataset.confirm;
  confirm.onclick = () => {
    target.value = ['age','budget'].includes(target.id) ? numericDigits(input.value.trim()) : input.value.trim();
    target.dispatchEvent(new Event('input',{bubbles:true}));
    if (target.id === 'budget') target.form.elements.unsure.checked = false;
    review.remove();
    review = null;
    target.focus();
  };
  review.append(label, confirm);
  button.closest('.inline,.actions').after(review);
  input.focus();
}
document.querySelectorAll('[data-mic]').forEach(button => {
  button.onclick = () => {
    stop();
    const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!Recognition) return notice('unavailable');
    try {
      recognition = new Recognition();
      recognition.lang = locales[lang];
      recognition.interimResults = false;
      recognition.onstart = () => {
        button.classList.toggle('is-listening', true);
        notice('listening', true);
      };
      recognition.onerror = () => {
        button.classList.toggle('is-listening', false);
        notice('unavailable');
      };
      recognition.onend = () => {
        button.classList.toggle('is-listening', false);
        if (state.classList.contains('busy')) notice('');
      };
      recognition.onresult = event => {
        button.classList.toggle('is-listening', false);
        confirmWords(document.getElementById(button.dataset.mic), event.results[0][0].transcript, button);
      };
      recognition.start();
    } catch { notice('unavailable'); }
  };
});
// Browsers may block speech before a gesture, or load their voice list later.
function speakPrompt() {
  const synth = window.speechSynthesis;
  const voices = synth?.getVoices() || [];
  const voice = voices.find(v => v.lang.toLowerCase() === locales[lang].toLowerCase()) ||
    voices.find(v => v.lang.toLowerCase().split(/[-_]/)[0] === lang);
  const prompt = document.querySelector('[data-readable]');
  if (!voice || !window.SpeechSynthesisUtterance || !prompt) {
    notice('unavailable');
    return;
  }
  const utterance = new SpeechSynthesisUtterance((prompt.textContent || prompt.innerText).trim());
  utterance.voice = voice;
  utterance.lang = voice.lang;
  utterance.onstart = () => notice('speaking',true);
  utterance.onend = () => notice('');
  utterance.onerror = event => {
    if (!['interrupted','canceled'].includes(event.error)) notice('unavailable');
  };
  try { synth.speak(utterance); } catch { notice('unavailable'); }
}
document.querySelectorAll('[data-speak]').forEach(button => {
  button.onclick = () => { stop(); speakPrompt(); };
});
if (document.querySelector('[data-autospeak]')) {
  const synth = window.speechSynthesis;
  if (synth && !synth.getVoices().length) {
    let active = true;
    function ready() {
      if (!active || !synth.getVoices().length) return;
      cancelAuto();
      speakPrompt();
    }
    const timer = window.setTimeout(() => { cancelAuto(); speakPrompt(); }, 1500);
    cancelAuto = () => {
      active = false;
      window.clearTimeout(timer);
      synth.removeEventListener('voiceschanged', ready);
    };
    synth.addEventListener('voiceschanged', ready);
  } else speakPrompt();
}
// Unaccepted recognition is never submitted by pressing Enter elsewhere.
document.addEventListener?.('submit', event => {
  if (review) {
    event.preventDefault();
    review.querySelector('input').focus();
    notice('heard');
  }
});
document.querySelectorAll('.matchform').forEach(form => form.addEventListener('submit', () => notice('matching',true)));
const budgetInput = document.querySelector('#budget');
budgetInput?.addEventListener('input', () => {
  if (budgetInput.value.trim()) budgetInput.form.elements.unsure.checked = false;
});
window.addEventListener('pagehide', stop);
