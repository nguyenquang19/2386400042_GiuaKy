const API = '/api/v1';

const PAGE_TITLES = {
  exams: 'Danh sách & Quản lý đề thi',
  import: 'Import đề thi từ file Word (.docx)',
  preview: 'Xem trước & Chỉnh sửa đề thi',
  stats: 'Thống kê & Top 10 câu sai nhiều nhất',
};

let allExams = [];
let currentExamDetail = null;
let filteredQuestions = [];
let currentQuestionIdx = 0;
let selectedPartFilter = 'all';
let selectedDocxFile = null;

function showToast(msg, type = 'info') {
  const el = document.getElementById('toast');
  el.textContent = msg;
  el.className = `toast ${type}`;
  clearTimeout(window.__toastTimer);
  window.__toastTimer = setTimeout(() => el.classList.add('hidden'), 3400);
}

function escapeHtml(str) {
  const d = document.createElement('div');
  d.textContent = str ?? '';
  return d.innerHTML;
}

function switchView(viewName) {
  document.querySelectorAll('.nav-item').forEach(btn => {
    btn.classList.toggle('active', btn.dataset.view === viewName);
  });
  document.querySelectorAll('.view').forEach(v => {
    v.classList.toggle('active', v.id === `view-${viewName}`);
  });
  document.getElementById('page-title').textContent = PAGE_TITLES[viewName] || '';

  if (viewName === 'exams') loadOverview();
  if (viewName === 'preview') ensurePreviewLoaded();
  if (viewName === 'stats') ensureStatsLoaded();
}

document.querySelectorAll('.nav-item').forEach(btn => {
  btn.addEventListener('click', () => switchView(btn.dataset.view));
});

async function loadOverview() {
  try {
    const res = await fetch(`${API}/exams/statistics/overview`);
    const data = await res.json();
    allExams = data.exams || [];

    document.getElementById('kpi-total-exams').textContent = data.total_exams;
    document.getElementById('kpi-published-exams').textContent = data.published_exams;
    document.getElementById('kpi-total-attempts').textContent = data.total_attempts;
    document.getElementById('kpi-avg-score').textContent = `${data.overall_avg_score.toFixed(1)} / 100`;

    renderExamTable();
    populateExamSelects();
  } catch (err) {
    showToast('Không thể kết nối máy chủ API.', 'error');
  }
}

function renderExamTable() {
  const tbody = document.getElementById('exam-table-body');
  if (!allExams.length) {
    tbody.innerHTML = `<tr><td colspan="8" class="empty-cell">Chưa có đề thi nào. Nhấn <strong>+ Import đề thi từ Word (.docx)</strong> để bắt đầu.</td></tr>`;
    return;
  }

  tbody.innerHTML = allExams.map(e => `
    <tr>
      <td><strong>${escapeHtml(e.title)}</strong><div class="muted">${escapeHtml(e.source_filename || '')}</div></td>
      <td>${e.duration_minutes} phút</td>
      <td>${e.total_questions} câu</td>
      <td><span class="muted">P5:${e.part5_count} · P6:${e.part6_count} · P7:${e.part7_count}</span></td>
      <td>
        ${e.is_published
          ? '<span class="badge badge-success">Đã xuất bản</span>'
          : '<span class="badge badge-warning">Bản nháp</span>'}
      </td>
      <td>${e.attempt_count} lượt</td>
      <td><strong>${e.avg_score.toFixed(1)}</strong></td>
      <td>
        <div class="action-group">
          <button class="btn btn-sm btn-secondary" onclick="openPreview(${e.id})">Xem/Sửa</button>
          <button class="btn btn-sm ${e.is_published ? 'btn-soft-warning' : 'btn-soft-primary'}"
                  onclick="togglePublish(${e.id}, ${!e.is_published})">
            ${e.is_published ? 'Ngừng mở' : 'Xuất bản'}
          </button>
          <button class="btn btn-sm btn-outline-primary" onclick="openStats(${e.id})">Thống kê</button>
          <button class="btn btn-sm btn-soft-danger" onclick="deleteExam(${e.id}, '${escapeHtml(e.title)}')">Xóa</button>
        </div>
      </td>
    </tr>
  `).join('');
}

function populateExamSelects() {
  const prevSel = document.getElementById('preview-exam-select');
  const statSel = document.getElementById('stats-exam-select');
  const opts = allExams.map(e => `<option value="${e.id}">${escapeHtml(e.title)} (${e.total_questions} câu)</option>`).join('');
  const prevVal = prevSel.value;
  const statVal = statSel.value;
  prevSel.innerHTML = opts || '<option value="">-- Chưa có đề thi --</option>';
  statSel.innerHTML = opts || '<option value="">-- Chưa có đề thi --</option>';
  if (prevVal && allExams.some(e => String(e.id) === prevVal)) prevSel.value = prevVal;
  if (statVal && allExams.some(e => String(e.id) === statVal)) statSel.value = statVal;
}

async function togglePublish(examId, publishState) {
  const res = await fetch(`${API}/exams/${examId}/publish`, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ is_published: publishState }),
  });
  if (res.ok) {
    showToast(publishState ? 'Đã xuất bản đề thi! Sinh viên có thể thi ngay.' : 'Đã ngừng xuất bản đề thi.', 'success');
    await loadOverview();
    if (currentExamDetail && currentExamDetail.id === examId) {
      currentExamDetail.is_published = publishState;
      updatePreviewPublishButton();
    }
  } else {
    showToast('Cập nhật trạng thái thất bại.', 'error');
  }
}

async function deleteExam(examId, title) {
  if (!confirm(`Bạn có chắc chắn muốn xóa đề thi "${title}"?`)) return;
  const res = await fetch(`${API}/exams/${examId}`, { method: 'DELETE' });
  if (res.ok) {
    showToast('Đã xóa đề thi.', 'success');
    if (currentExamDetail && currentExamDetail.id === examId) currentExamDetail = null;
    loadOverview();
  } else {
    showToast('Xóa đề thi thất bại.', 'error');
  }
}

// =====================================================================
// VIEW 2: Import Word (.docx)
// =====================================================================
const dropzone = document.getElementById('dropzone');
const fileInput = document.getElementById('docx-file-input');
const uploadBtn = document.getElementById('btn-upload-docx');

function setSelectedFile(file) {
  selectedDocxFile = file;
  const info = document.getElementById('selected-file-name');
  if (file) {
    info.textContent = `Đã chọn: ${file.name} (${(file.size / 1024).toFixed(1)} KB)`;
    uploadBtn.disabled = false;
  } else {
    info.textContent = '';
    uploadBtn.disabled = true;
  }
}

fileInput.addEventListener('change', () => setSelectedFile(fileInput.files[0] || null));
dropzone.addEventListener('dragover', e => { e.preventDefault(); dropzone.classList.add('dragover'); });
dropzone.addEventListener('dragleave', () => dropzone.classList.remove('dragover'));
dropzone.addEventListener('drop', e => {
  e.preventDefault();
  dropzone.classList.remove('dragover');
  if (e.dataTransfer.files.length) setSelectedFile(e.dataTransfer.files[0]);
});

uploadBtn.addEventListener('click', async () => {
  if (!selectedDocxFile) return;
  const box = document.getElementById('import-result-box');
  uploadBtn.disabled = true;
  uploadBtn.textContent = 'Đang kiểm tra & đọc file...';

  const formData = new FormData();
  formData.append('file', selectedDocxFile);

  try {
    const res = await fetch(`${API}/exams/upload`, { method: 'POST', body: formData });
    const data = await res.json();
    box.classList.remove('hidden', 'error', 'success');

    if (res.ok) {
      box.classList.add('success');
      box.innerHTML = `
        <h4>✅ ${escapeHtml(data.message)}</h4>
        <p>Đề thi được lưu ở trạng thái <strong>Bản nháp</strong>. Bạn có thể chuyển sang tab <strong>Xem trước &amp; Chỉnh sửa</strong> để rà soát lỗi chính tả rồi Xuất bản.</p>
        <div style="margin-top:10px;">
          <button class="btn btn-sm btn-primary" onclick="openPreview(${data.exam.id})">Xem trước đề thi vừa import</button>
        </div>
      `;
      setSelectedFile(null);
      fileInput.value = '';
      loadOverview();
      showToast('Import đề thi thành công!', 'success');
    } else {
      box.classList.add('error');
      const items = (data.errors || []).map(err => `<li>${escapeHtml(err)}</li>`).join('');
      box.innerHTML = `
        <h4>❌ ${escapeHtml(data.message || 'File Word không hợp lệ.')}</h4>
        <ul>${items}</ul>
      `;
      showToast('Import thất bại — đã hủy toàn bộ không lưu vào CSDL.', 'error');
    }
  } catch (err) {
    box.classList.remove('hidden', 'success');
    box.classList.add('error');
    box.innerHTML = '<h4>❌ Lỗi kết nối tới server backend.</h4>';
  } finally {
    uploadBtn.disabled = !selectedDocxFile;
    uploadBtn.textContent = 'Kiểm tra & Import vào CSDL';
  }
});

// =====================================================================
// VIEW 3: Preview & Inline Edit
// =====================================================================
function openPreview(examId) {
  switchView('preview');
  document.getElementById('preview-exam-select').value = String(examId);
  loadExamForPreview(examId);
}

async function ensurePreviewLoaded() {
  if (!allExams.length) await loadOverview();
  const sel = document.getElementById('preview-exam-select');
  if (sel.value) {
    if (!currentExamDetail || String(currentExamDetail.id) !== sel.value) {
      await loadExamForPreview(sel.value);
    }
  }
}

async function loadExamForPreview(examId) {
  if (!examId) return;
  const res = await fetch(`${API}/exams/${examId}`);
  if (!res.ok) {
    showToast('Không tải được chi tiết đề thi.', 'error');
    return;
  }
  currentExamDetail = await res.json();
  document.getElementById('meta-title').value = currentExamDetail.title;
  document.getElementById('meta-duration').value = currentExamDetail.duration_minutes;
  document.getElementById('meta-description').value = currentExamDetail.description || '';
  updatePreviewPublishButton();
  filterPreviewPart('all');
}

function updatePreviewPublishButton() {
  const btn = document.getElementById('btn-preview-publish');
  if (!currentExamDetail) return;
  if (currentExamDetail.is_published) {
    btn.textContent = 'Ngừng xuất bản';
    btn.className = 'btn btn-soft-warning';
  } else {
    btn.textContent = 'Xuất bản ca thi';
    btn.className = 'btn btn-success';
  }
}

async function togglePublishFromPreview() {
  if (!currentExamDetail) return;
  await togglePublish(currentExamDetail.id, !currentExamDetail.is_published);
}

async function saveExamMeta() {
  if (!currentExamDetail) return;
  const res = await fetch(`${API}/exams/${currentExamDetail.id}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      title: document.getElementById('meta-title').value,
      duration_minutes: Number(document.getElementById('meta-duration').value),
      description: document.getElementById('meta-description').value,
    }),
  });
  if (res.ok) {
    showToast('Đã lưu thông tin đề thi.', 'success');
    loadOverview();
  } else {
    showToast('Lưu thông tin đề thất bại.', 'error');
  }
}

function filterPreviewPart(part) {
  selectedPartFilter = part;
  document.querySelectorAll('.tab-btn').forEach(b => {
    b.classList.toggle('active', b.dataset.part === String(part));
  });
  if (!currentExamDetail) return;
  filteredQuestions = part === 'all'
    ? currentExamDetail.questions
    : currentExamDetail.questions.filter(q => q.part === Number(part));
  currentQuestionIdx = 0;
  renderPreviewGrid();
  renderCurrentQuestion();
}

function renderPreviewGrid() {
  const grid = document.getElementById('preview-q-grid');
  grid.innerHTML = filteredQuestions.map((q, idx) => `
    <button class="q-cell ${idx === currentQuestionIdx ? 'active' : ''}" onclick="selectPreviewQuestion(${idx})">
      ${q.question_number}
    </button>
  `).join('');
}

function selectPreviewQuestion(idx) {
  currentQuestionIdx = idx;
  renderPreviewGrid();
  renderCurrentQuestion();
}

function movePreviewQuestion(delta) {
  const next = currentQuestionIdx + delta;
  if (next >= 0 && next < filteredQuestions.length) {
    selectPreviewQuestion(next);
  }
}

function renderCurrentQuestion() {
  const fields = document.getElementById('question-editor-fields');
  const passageCard = document.getElementById('passage-editor-card');
  const q = filteredQuestions[currentQuestionIdx];

  if (!q) {
    document.getElementById('edit-q-heading').textContent = 'Không có câu hỏi nào.';
    fields.classList.add('hidden');
    passageCard.classList.add('hidden');
    return;
  }

  fields.classList.remove('hidden');
  document.getElementById('edit-q-heading').textContent = `Câu ${q.question_number} · Part ${q.part}`;
  document.getElementById('edit-q-answer-badge').textContent = `Đáp án đúng: ${q.correct_option}`;
  document.getElementById('edit-q-text').value = q.question_text;
  document.getElementById('edit-q-hint').value = q.hint;
  document.getElementById('edit-shuffle-q').checked = q.allow_shuffle_question;
  document.getElementById('edit-shuffle-a').checked = q.allow_shuffle_answers;

  ['A', 'B', 'C', 'D'].forEach(k => {
    const ch = q.choices.find(c => c.option_key === k);
    document.getElementById(`edit-opt-${k}`).value = ch ? ch.option_text : '';
    const radio = document.querySelector(`input[name="correct_opt"][value="${k}"]`);
    radio.checked = (q.correct_option === k);
    const wrap = document.querySelector(`.option-edit[data-opt="${k}"]`);
    wrap.classList.toggle('correct', q.correct_option === k);
  });

  if (q.passage_id) {
    const p = currentExamDetail.passages.find(item => item.id === q.passage_id);
    if (p) {
      passageCard.classList.remove('hidden');
      document.getElementById('passage-part-badge').textContent = `PART ${p.part}`;
      document.getElementById('edit-passage-title').value = p.title;
      document.getElementById('edit-passage-content').value = p.content;
    } else {
      passageCard.classList.add('hidden');
    }
  } else {
    passageCard.classList.add('hidden');
  }
}

document.querySelectorAll('input[name="correct_opt"]').forEach(r => {
  r.addEventListener('change', () => {
    ['A', 'B', 'C', 'D'].forEach(k => {
      document.querySelector(`.option-edit[data-opt="${k}"]`).classList.toggle('correct', r.value === k && r.checked);
    });
    document.getElementById('edit-q-answer-badge').textContent = `Đáp án đúng: ${r.value}`;
  });
});

async function saveCurrentPassage() {
  const q = filteredQuestions[currentQuestionIdx];
  if (!q || !q.passage_id) return;
  const title = document.getElementById('edit-passage-title').value;
  const content = document.getElementById('edit-passage-content').value;
  const res = await fetch(`${API}/exams/${currentExamDetail.id}/passages/${q.passage_id}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ title, content }),
  });
  if (res.ok) {
    const updated = await res.json();
    const idx = currentExamDetail.passages.findIndex(p => p.id === updated.id);
    if (idx !== -1) currentExamDetail.passages[idx] = updated;
    showToast('Đã lưu nội dung bài đọc!', 'success');
  } else {
    showToast('Lỗi khi lưu bài đọc.', 'error');
  }
}

async function saveCurrentQuestion() {
  const q = filteredQuestions[currentQuestionIdx];
  if (!q) return;
  const correctRadio = document.querySelector('input[name="correct_opt"]:checked');
  const payload = {
    question_text: document.getElementById('edit-q-text').value,
    choices: {
      A: document.getElementById('edit-opt-A').value,
      B: document.getElementById('edit-opt-B').value,
      C: document.getElementById('edit-opt-C').value,
      D: document.getElementById('edit-opt-D').value,
    },
    correct_option: correctRadio ? correctRadio.value : q.correct_option,
    hint: document.getElementById('edit-q-hint').value,
    allow_shuffle_question: document.getElementById('edit-shuffle-q').checked,
    allow_shuffle_answers: document.getElementById('edit-shuffle-a').checked,
  };
  const res = await fetch(`${API}/exams/${currentExamDetail.id}/questions/${q.id}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  if (res.ok) {
    const updated = await res.json();
    filteredQuestions[currentQuestionIdx] = updated;
    const origIdx = currentExamDetail.questions.findIndex(item => item.id === updated.id);
    if (origIdx !== -1) currentExamDetail.questions[origIdx] = updated;
    renderCurrentQuestion();
    showToast(`Đã cập nhật Câu ${updated.question_number}!`, 'success');
  } else {
    showToast('Lỗi khi lưu câu hỏi.', 'error');
  }
}

// =====================================================================
// VIEW 4: Analytics & Top 10 Missed
// =====================================================================
function openStats(examId) {
  switchView('stats');
  document.getElementById('stats-exam-select').value = String(examId);
  loadExamStats(examId);
}

async function ensureStatsLoaded() {
  if (!allExams.length) await loadOverview();
  const sel = document.getElementById('stats-exam-select');
  if (sel.value) await loadExamStats(sel.value);
}

async function loadExamStats(examId) {
  if (!examId) return;
  const res = await fetch(`${API}/exams/${examId}/statistics`);
  if (!res.ok) return;
  const data = await res.json();

  document.getElementById('stat-attempts').textContent = data.total_attempts;
  document.getElementById('stat-avg-score').textContent = `${data.avg_score.toFixed(1)} / 100`;
  document.getElementById('stat-avg-toeic').textContent = `Ước tính ~${Math.round(data.avg_estimated_toeic)} điểm RC`;

  const pAcc = [5, 6, 7].map(p => {
    const found = data.part_accuracy.find(x => x.part === p);
    return found ? `${found.accuracy_pct.toFixed(0)}%` : '-';
  }).join(' / ');
  document.getElementById('stat-part-acc').textContent = pAcc;

  const chart = document.getElementById('top10-chart');
  if (!data.total_attempts) {
    document.getElementById('stat-worst-q').textContent = '—';
    document.getElementById('stat-worst-rate').textContent = 'Chưa có dữ liệu';
    chart.innerHTML = '<p class="muted">Chưa có sinh viên nào nộp bài cho đề thi này.</p>';
    return;
  }

  const top = data.top_missed_questions || [];
  if (top.length) {
    document.getElementById('stat-worst-q').textContent = `Câu ${top[0].question_number}`;
    document.getElementById('stat-worst-rate').textContent = `${top[0].missed_rate_pct}% sinh viên sai/bỏ qua`;
  }

  chart.innerHTML = top.map(item => {
    const color = item.missed_rate_pct >= 60 ? '#DC2626' : (item.missed_rate_pct >= 30 ? '#D97706' : '#2563EB');
    return `
      <div class="missed-row">
        <div class="missed-rank">#${item.rank}</div>
        <div class="missed-info">
          <strong>Câu ${item.question_number} (Part ${item.part}) · Đáp án: ${item.correct_option}</strong>
          <span>${escapeHtml(item.question_text.slice(0, 95))}${item.question_text.length > 95 ? '...' : ''}</span>
        </div>
        <div class="bar-track">
          <div class="bar-fill" style="width:${Math.max(4, item.missed_rate_pct)}%; background:${color};"></div>
        </div>
        <div class="missed-stat" style="color:${color};">
          ${item.missed_count}/${item.total_attempts} sai (${item.missed_rate_pct}%)
        </div>
      </div>
    `;
  }).join('');
}

// Initial load
loadOverview();
