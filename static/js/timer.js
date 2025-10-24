import { startFocus, startBreak, completeSession, cancelSession, getActive, getNextPhase } from './api.js';

const timeDisplay = document.getElementById('timeDisplay');
const statusDisplay = document.getElementById('statusDisplay');
const nextPhaseEl = document.getElementById('nextPhase');
const btnFocus = document.getElementById('startFocus');
const btnBreak = document.getElementById('startBreak');
const btnComplete = document.getElementById('completeSession');
const btnCancel = document.getElementById('cancelSession');

let activeSession = null;
let remainingSeconds = 0;
let intervalId = null;

function format(seconds) {
  const m = Math.floor(seconds / 60);
  const s = seconds % 60;
  return `${String(m).padStart(2,'0')}:${String(s).padStart(2,'0')}`;
}

function updateDisplay() {
  timeDisplay.textContent = format(remainingSeconds);
  statusDisplay.textContent = activeSession ? `${activeSession.type.toUpperCase()} (${activeSession.status})` : 'IDLE';
  btnComplete.disabled = !activeSession || activeSession.status !== 'active';
  btnCancel.disabled = !activeSession || activeSession.status !== 'active';
}

async function refreshNextPhase() {
  try {
    const decision = await getNextPhase();
    nextPhaseEl.textContent = `Next: ${decision.next_type} (${decision.is_long_break ? 'long' : 'normal'})`;
  } catch (e) {
    nextPhaseEl.textContent = '';
  }
}

function startTick() {
  clearInterval(intervalId);
  intervalId = setInterval(() => {
    if (remainingSeconds > 0) {
      remainingSeconds -= 1;
      updateDisplay();
    }
  }, 1000);
}

async function loadActive() {
  try {
    const data = await getActive();
    activeSession = data.session;
    remainingSeconds = data.remaining_seconds;
    updateDisplay();
    if (activeSession && activeSession.status === 'active') {
      startTick();
    }
  } catch (e) {
    console.error(e);
  }
}

btnFocus.addEventListener('click', async () => {
  try {
    const res = await startFocus();
    activeSession = res.session;
    remainingSeconds = res.remaining_seconds;
    updateDisplay();
    startTick();
    refreshNextPhase();
  } catch (e) { alert(e.message); }
});

btnBreak.addEventListener('click', async () => {
  try {
    // TODO: UI から short/long 選択拡張予定
    const res = await startBreak(true);
    activeSession = res.session;
    remainingSeconds = res.remaining_seconds;
    updateDisplay();
    startTick();
    refreshNextPhase();
  } catch (e) { alert(e.message); }
});

btnComplete.addEventListener('click', async () => {
  if (!activeSession) return;
  try {
    const res = await completeSession(activeSession.id);
    activeSession = res.session;
    remainingSeconds = res.remaining_seconds;
    updateDisplay();
    refreshNextPhase();
  } catch (e) { alert(e.message); }
});

btnCancel.addEventListener('click', async () => {
  if (!activeSession) return;
  try {
    const res = await cancelSession(activeSession.id);
    activeSession = res.session;
    remainingSeconds = res.remaining_seconds;
    updateDisplay();
    refreshNextPhase();
  } catch (e) { alert(e.message); }
});

// 初期ロード
loadActive();
refreshNextPhase();
setInterval(loadActive, 10000); // 10秒毎にサーバ同期
