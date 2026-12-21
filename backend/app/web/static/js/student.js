const API = '/api/v1/student';

let session = null;
let passageMap = {};
let answers = {}; // question_id -> canonical option_key (A/B/C/D) or null
let currentIdx = 0;
let remainingSeconds = 0;
let timerInterval = null;
let warnedLowTime = false;
let isLocked = false;
let isSubmitting = false;
let lastResult = null;
let reviewFilter = 'all';

function esc(str) {
  const d = document.createElement('div');
  d.textContent = str ?? '';
  return d.innerHTML;
}

function showPhoneToast(msg, type = 'info') {
  const el = document.getElementById('phone-toast');
  el.textContent = msg;
  el.className = `phone-toast ${type}`;
  clearTimeout(window.__ptTimer);
  window.__ptTimer = setTimeout(() => el.classList.add('hidden'), 3200);
}

function showScreen(name) {
  document.querySelectorAll('.phone-screen').forEach(s => s.classList.remove('active'));
  document.getElementById(`screen-${name}`).classList.add('active');
  document.getElementById('demo-tools').classList.toggle('hidden', name !== 'exam');
}

function updateStudentHeader() {
  const code = document.getElementById('student-code').value.trim() || 'MSSV';
  const name = document.getElementById('student-name').value.trim() || 'Sinh viên';
  document.getElementById('header-student-label').textContent = `Sinh viên: ${name} · ${code}`;
}

// =====================================================================
// SCREEN 1: Published Exams List
// =====================================================================
async function loadPublishedExams() {
  const listEl = document.getElementById('published-exam-list');
  try {
    const res = await fetch(`${API}/exams`);
    if (!res.ok) throw new Error('HTTP ' + res.status);
    const exams = await res.json();
    document.getElementById('exam-list-heading').textContent = `Đề thi đang mở (${exams.length})`;

    if (!exams.length) {
      listEl.innerHTML = `<div class="empty-card">Hiện chưa có đề thi nào được giảng viên xuất bản.<br/>Hãy vào Cổng Giảng Viên và nhấn <strong>Xuất bản</strong>.</div>`;
      return;
    }

    listEl.innerHTML = exams.map(e => `
      <div class="exam-card">
        <h3>${esc(e.title)}</h3>
        ${e.description ? `<p>${esc(e.description)}</p>` : ''}
        <div class="badge-row">
          <span class="badge badge-primary">⏱ ${e.duration_minutes} phút</span>
          <span class="badge badge-success">📝 ${e.total_questions} câu</span>
        </div>
        <button class="btn-primary-full" onclick="startExam(${e.id})">Bắt đầu thi ngay</button>
      </div>
    `).join('');
  } catch (err) {
    listEl.innerHTML = `<div class="empty-card" style="color:#DC2626;">Không kết nối được backend API.<br/>Hãy kiểm tra server cổng 8000.</div>`;
  }
}

async function startExam(examId) {
  const student_code = document.getElementById('student-code').value.trim();
  const student_name = document.getElementById('student-name').value.trim();
  if (!student_code || !student_name) {
    showPhoneToast('Vui lòng nhập MSSV và Họ tên!', 'danger');
    return;
  }

  try {
    const res = await fetch(`${API}/exams/${examId}/start`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ student_code, student_name }),
    });
    const data = await res.json();
    if (!res.ok) {
      showPhoneToast(data.detail || 'Không thể bắt đầu thi.', 'danger');
      return;
    }

    session = data;
    passageMap = {};
    (session.passages || []).forEach(p => { passageMap[p.id] = p; });
    answers = {};
    currentIdx = 0;
    remainingSeconds = session.duration_minutes * 60;
    warnedLowTime = false;
    isLocked = false;
    isSubmitting = false;

    document.getElementById('low-time-banner').classList.add('hidden');
    document.getElementById('timer-badge').classList.remove('warn');
    document.getElementById('btn-top-submit').disabled = false;

    showScreen('exam');
    renderQuestion();
    startTimer();
  } catch (err) {
    showPhoneToast('Lỗi kết nối server.', 'danger');
  }
}

// =====================================================================
// SCREEN 2 & 3: Exam Taking + Timer + Draft Save + Deselect
// =====================================================================
function formatTime(sec) {
  const m = Math.floor(sec / 60);
  const s = sec % 60;
  return `${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`;
}

function updateTimerUI() {
  const badge = document.getElementById('timer-badge');
  const isLow = remainingSeconds <= 300;
  badge.textContent = `⏱ ${formatTime(remainingSeconds)}`;
  badge.classList.toggle('warn', isLow);
  document.getElementById('low-time-banner').classList.toggle('hidden', !isLow);

  if (isLow && !warnedLowTime) {
    warnedLowTime = true;
    showPhoneToast('⚠ Chỉ còn dưới 5 phút làm bài!', 'danger');
  }
}

function startTimer() {
  clearInterval(timerInterval);
  updateTimerUI();
  timerInterval = setInterval(() => {
    if (remainingSeconds <= 1) {
      clearInterval(timerInterval);
      remainingSeconds = 0;
      isLocked = true;
      updateTimerUI();
      renderQuestion();
      showPhoneToast('Hết giờ! Tự động thu bài & khóa đáp án.', 'danger');
      submitExam(true);
      return;
    }
    remainingSeconds--;
    updateTimerUI();
  }, 1000);
}

// Demo helper button outside phone frame
function demoSetTime(sec) {
  if (!session || isLocked || isSubmitting) return;
  remainingSeconds = sec;
  warnedLowTime = false;
  updateTimerUI();
}

function getAnsweredCount() {
  return Object.values(answers).filter(v => v !== null && v !== undefined && v !== '').length;
}

function renderQuestion() {
  if (!session || !session.questions.length) return;
  const q = session.questions[currentIdx];
  const total = session.questions.length;
  const done = getAnsweredCount();

  document.getElementById('prog-left').textContent = `Câu ${currentIdx + 1} / ${total} · Part ${q.part}`;
  document.getElementById('prog-right').textContent = `Đã làm: ${done}/${total}`;
  document.getElementById('progress-fill').style.width = `${(done / total) * 100}%`;
  document.getElementById('btn-grid').textContent = `Bảng câu (${done}/${total})`;
  document.getElementById('btn-prev').disabled = currentIdx === 0;
  document.getElementById('btn-next').textContent = currentIdx < total - 1 ? 'Tiếp →' : 'Nộp bài';

  // Passage card for Part 6 & Part 7
  const pCard = document.getElementById('passage-card');
  if (q.passage_id && passageMap[q.passage_id]) {
    const p = passageMap[q.passage_id];
    pCard.classList.remove('hidden');
    document.getElementById('passage-badge').textContent = `PART ${p.part} · ${p.title}`;
    // Highlight [131]..[146] blank markers cleanly
    const highlighted = esc(p.content).replace(/\[(\d{3})\]/g, '<span class="blank-hl">[$1]</span>');
    document.getElementById('passage-content').innerHTML = highlighted;
  } else {
    pCard.classList.add('hidden');
  }

  document.getElementById('question-badge').textContent = `PART ${q.part} · Câu ${q.question_number}`;
  document.getElementById('question-stem').textContent = q.question_text;

  const optsEl = document.getElementById('options-container');
  const selectedKey = answers[q.id] ?? null;
  optsEl.innerHTML = q.choices.map(ch => {
    const isSel = selectedKey === ch.option_key;
    return `
      <button class="option-card ${isSel ? 'selected' : ''} ${isLocked ? 'locked' : ''}"
              onclick="toggleOption(${q.id}, '${ch.option_key}')">
        <div class="opt-circle">${esc(ch.display_label)}</div>
        <div class="opt-text">${esc(ch.option_text)}</div>
      </button>
    `;
  }).join('');

  document.getElementById('exam-scroll').scrollTop = 0;
}

function toggleOption(questionId, canonicalKey) {
  if (isLocked || isSubmitting) return;
  if (answers[questionId] === canonicalKey) {
    answers[questionId] = null; // deselect / cancel selection
  } else {
    answers[questionId] = canonicalKey;
  }
  localStorage.setItem(`toeic_draft_${session.attempt_id}`, JSON.stringify(answers));
  renderQuestion();

  // Save draft to backend silently
  fetch(`${API}/attempts/${session.attempt_id}/answers`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      answers: [{ question_id: questionId, selected_option: answers[questionId] }],
    }),
  }).catch(() => {});
}

function moveQuestion(delta) {
  if (!session) return;
  const next = currentIdx + delta;
  if (next >= 0 && next < session.questions.length) {
    currentIdx = next;
    renderQuestion();
  }
}

function handleNextButton() {
  if (!session) return;
  if (currentIdx < session.questions.length - 1) {
    moveQuestion(1);
  } else {
    openSubmitModal();
  }
}

function confirmExitExam() {
  if (confirm('Tiến trình đã được lưu tạm. Bạn muốn quay lại danh sách đề thi?')) {
    clearInterval(timerInterval);
    showScreen('list');
  }
}

// =====================================================================
// Bottom Sheet: 100-Cell Question Grid
// =====================================================================
function openQuestionSheet() {
  if (!session) return;
  const done = getAnsweredCount();
  document.getElementById('sheet-title').textContent = `Bảng câu hỏi (Đã làm ${done}/${session.questions.length})`;
  const grid = document.getElementById('sheet-grid');
  grid.innerHTML = session.questions.map((q, idx) => {
    const cls = idx === currentIdx ? 'current' : (answers[q.id] ? 'answered' : '');
    return `<button class="cell ${cls}" onclick="jumpToIndex(${idx})">${q.question_number}</button>`;
  }).join('');
  document.getElementById('grid-overlay').classList.remove('hidden');
}

function closeQuestionSheet() {
  document.getElementById('grid-overlay').classList.add('hidden');
}

function jumpToIndex(idx) {
  currentIdx = idx;
  closeQuestionSheet();
  renderQuestion();
}

function jumpToPart(part) {
  if (!session) return;
  const idx = session.questions.findIndex(q => q.part === part);
  if (idx !== -1) jumpToIndex(idx);
}

// =====================================================================
// Submit Confirm Modal & Grading
// =====================================================================
function openSubmitModal() {
  if (!session || isSubmitting) return;
  const total = session.questions.length;
  const done = getAnsweredCount();
  const unanswered = total - done;

  const badge = document.getElementById('confirm-badge');
  const title = document.getElementById('confirm-title');
  const body = document.getElementById('confirm-body');

  if (unanswered > 0) {
    badge.className = 'badge badge-warning';
    badge.textContent = '⚠ Xác nhận nộp bài';
    title.textContent = `Bạn còn ${unanswered} câu chưa hoàn thành!`;
    body.textContent = `Đã trả lời: ${done} câu · Chưa làm: ${unanswered} câu.\nSau khi nộp bài bạn không thể thay đổi đáp án. Bạn chắc chắn muốn nộp bài ngay?`;
  } else {
    badge.className = 'badge badge-success';
    badge.textContent = '✓ Hoàn thành tất cả';
    title.textContent = `Đã trả lời đủ ${total}/${total} câu!`;
    body.textContent = 'Sau khi nộp bài không thể chỉnh sửa đáp án. Xác nhận nộp bài ngay?';
  }
  document.getElementById('submit-overlay').classList.remove('hidden');
}

function closeSubmitModal() {
  document.getElementById('submit-overlay').classList.add('hidden');
}

async function submitExam(autoSubmitted = false) {
  if (!session || isSubmitting) return;
  isSubmitting = true;
  isLocked = true;
  clearInterval(timerInterval);
  closeSubmitModal();
  document.getElementById('btn-top-submit').disabled = true;

  // Convert int keys -> string keys for API
  const strAnswers = {};
  Object.entries(answers).forEach(([k, v]) => { strAnswers[String(k)] = v; });

  try {
    const res = await fetch(`${API}/attempts/${session.attempt_id}/submit`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ answers: strAnswers, auto_submitted: autoSubmitted }),
    });
    const result = await res.json();
    if (!res.ok) {
      isSubmitting = false;
      isLocked = autoSubmitted;
      document.getElementById('btn-top-submit').disabled = false;
      showPhoneToast(result.detail || 'Lỗi nộp bài!', 'danger');
      return;
    }

    localStorage.removeItem(`toeic_draft_${session.attempt_id}`);
    lastResult = result;
    reviewFilter = 'all';
    renderResult();
    showScreen('result');
  } catch (err) {
    isSubmitting = false;
    isLocked = autoSubmitted;
    document.getElementById('btn-top-submit').disabled = false;
    showPhoneToast('Lỗi kết nối khi nộp bài.', 'danger');
  }
}

// =====================================================================
// SCREEN 5: Result & Review
// =====================================================================
function renderResult() {
  if (!lastResult) return;
  const r = lastResult;

  document.getElementById('res-kicker').textContent =
    r.status === 'auto_submitted' ? 'HẾT GIỜ · TỰ ĐỘNG THU BÀI' : 'KẾT QUẢ BÀI THI';
  document.getElementById('res-score').textContent = `${r.score.toFixed(0)} / 100`;
  document.getElementById('res-toeic').textContent = `Ước tính TOEIC Reading: ~${r.estimated_toeic} / 495`;
  document.getElementById('res-stu').textContent = `${r.student_name} · ${r.student_code}`;

  document.getElementById('res-correct').textContent = r.correct_count;
  document.getElementById('res-wrong').textContent = r.wrong_count;
  document.getElementById('res-skipped').textContent = r.skipped_count;

  document.getElementById('res-part-bars').innerHTML = r.part_results.map(p => {
    const pct = p.total > 0 ? (p.correct / p.total) * 100 : 0;
    return `
      <div class="part-bar-row">
        <strong>Part ${p.part}</strong>
        <div class="track"><div class="fill" style="width:${pct}%"></div></div>
        <span>${p.correct}/${p.total} đúng</span>
      </div>
    `;
  }).join('');

  document.querySelector('[data-filter="all"]').textContent = `Tất cả (${r.reviews.length})`;
  document.querySelector('[data-filter="wrong"]').textContent = `Sai (${r.wrong_count})`;
  document.querySelector('[data-filter="skipped"]').textContent = `Bỏ qua (${r.skipped_count})`;
  document.querySelector('[data-filter="correct"]').textContent = `Đúng (${r.correct_count})`;
  renderReviewList();
}

function setReviewFilter(f) {
  reviewFilter = f;
  document.querySelectorAll('#review-filters .chip').forEach(c => {
    c.classList.toggle('active', c.dataset.filter === f);
  });
  renderReviewList();
}

function renderReviewList() {
  if (!lastResult) return;
  const items = reviewFilter === 'all'
    ? lastResult.reviews
    : lastResult.reviews.filter(x => x.status === reviewFilter);

  const el = document.getElementById('review-list');
  if (!items.length) {
    el.innerHTML = `<div class="empty-card">Không có câu hỏi nào trong mục này.</div>`;
    return;
  }

  el.innerHTML = items.map(item => {
    const badgeCls = item.status === 'correct' ? 'badge-success' : (item.status === 'skipped' ? 'badge-warning' : 'badge-danger');
    const color = item.status === 'correct' ? '#16A34A' : (item.status === 'skipped' ? '#D97706' : '#DC2626');
    const label = item.status === 'correct' ? 'ĐÚNG' : (item.status === 'skipped' ? 'BỎ QUA' : 'SAI');
    return `
      <div class="review-card">
        <span class="badge ${badgeCls}">Câu ${item.question_number} · Part ${item.part} · ${label}</span>
        <div class="review-stem">${esc(item.question_text)}</div>
        <div class="review-ans" style="color:${color};">
          Bạn chọn: ${item.selected_option || 'Chưa chọn'} &nbsp;·&nbsp; Đáp án đúng: ${item.correct_option}
        </div>
        ${item.hint ? `<div class="hint-box">💡 Gợi ý: ${esc(item.hint)}</div>` : ''}
      </div>
    `;
  }).join('');
}

function backToExamList() {
  showScreen('list');
  loadPublishedExams();
}

// Initial load
loadPublishedExams();
