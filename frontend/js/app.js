(() => {
  "use strict";

  function escapeHtml(str) {
    return String(str ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function formatInline(text) {
    let out = escapeHtml(text);
    out = out.replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>");
    out = out.replace(/`([^`]+)`/g, "<code>$1</code>");
    out = out.replace(/\*([^*]+)\*/g, "<em>$1</em>");
    return out;
  }

  function formatMarkdown(md) {
    const lines = String(md || "").split(/\r?\n/);
    const html = [];
    let inList = false;

    for (const rawLine of lines) {
      const line = rawLine.trim();
      if (!line) {
        if (inList) {
          html.push("</ul>");
          inList = false;
        }
        continue;
      }
      if (line.startsWith("- ") || line.startsWith("* ")) {
        if (!inList) {
          html.push("<ul>");
          inList = true;
        }
        html.push(`<li>${formatInline(line.slice(2))}</li>`);
      } else {
        if (inList) {
          html.push("</ul>");
          inList = false;
        }
        if (line.startsWith("### ")) {
          html.push(`<p><strong>${formatInline(line.slice(4))}</strong></p>`);
        } else if (line.startsWith("> ")) {
          html.push(`<blockquote>${formatInline(line.slice(2))}</blockquote>`);
        } else {
          html.push(`<p>${formatInline(line)}</p>`);
        }
      }
    }
    if (inList) html.push("</ul>");
    return html.join("");
  }

  async function apiFetch(url, options = {}) {
    const res = await fetch(url, {
      headers: { "Content-Type": "application/json" },
      ...options,
    });
    const raw = await res.text();
    let data = {};
    try {
      data = raw ? JSON.parse(raw) : {};
    } catch (_e) {
      data = { detail: raw || `HTTP ${res.status}` };
    }
    if (!res.ok) {
      throw new Error(data.detail || `HTTP ${res.status}`);
    }
    return data;
  }

  function setGauge(arcId, percent, strokeColor = "#ffffff") {
    const arc = document.getElementById(arcId);
    if (!arc) return;
    const clamped = Math.max(0, Math.min(100, Number(percent) || 0));
    const circumference = 251.2;
    arc.style.strokeDashoffset = (circumference * (1 - clamped / 100)).toFixed(1);
    if (strokeColor) arc.style.stroke = strokeColor;
  }

  // =========================================================================
  // CHUYỂN TAB QUA SIDEBAR & MOBILE PILLS
  // =========================================================================
  let housingInitialized = false;
  let marketInitialized = false;
  let telcoInitialized = false;

  function switchTab(target) {
    document.querySelectorAll(".nav-item, .m-pill").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.tab === target);
    });
    document.querySelectorAll(".tab-panel").forEach((panel) => {
      panel.classList.toggle("active", panel.id === `tab-${target}`);
    });
    if (target === "housing" && !housingInitialized) {
      housingInitialized = true;
      runHousingPredict();
    }
    if (target === "market" && !marketInitialized) {
      marketInitialized = true;
      loadMarketOverview();
    }
    if (target === "telco" && !telcoInitialized) {
      telcoInitialized = true;
      runTelcoPredict();
    }
  }

  document.querySelectorAll(".nav-item, .m-pill").forEach((btn) => {
    btn.addEventListener("click", () => switchTab(btn.dataset.tab));
  });

  // =========================================================================
  // TAB 1: DỰ ĐOÁN & TƯ VẤN TIỂU ĐƯỜNG
  // =========================================================================
  const inpGlucose = document.getElementById("inp-glucose");
  const valGlucose = document.getElementById("val-glucose");
  const inpMmol = document.getElementById("inp-mmol");
  const glucosePin = document.getElementById("glucose-pin");
  const glucoseBanner = document.getElementById("glucose-status-banner");
  const chkMissingA1c = document.getElementById("chk-missing-hba1c");
  const inpA1c = document.getElementById("inp-hba1c");
  const inpWeight = document.getElementById("inp-weight");
  const inpHeight = document.getElementById("inp-height");
  const inpAge = document.getElementById("inp-age");
  const inpBp = document.getElementById("inp-bp");
  const inpMed = document.getElementById("inp-med");
  const bmiBadge = document.getElementById("bmi-badge");
  const inpEgfr = document.getElementById("inp-egfr");
  const kidneyBadge = document.getElementById("kidney-badge");
  const profileSelect = document.getElementById("profile-select");

  function readOptionalNumber(el) {
    if (!el || el.disabled) return null;
    const raw = String(el.value ?? "").trim();
    if (!raw) return null;
    const num = parseFloat(raw);
    return Number.isFinite(num) ? num : null;
  }

  function updateVitalsUI() {
    const glu = parseFloat(inpGlucose.value) || 120;
    const mmol = glu / 18.018;
    valGlucose.textContent = `${glu.toFixed(0)} mg/dL (${mmol.toFixed(1)} mmol/L)`;
    if (inpMmol && document.activeElement !== inpMmol) {
      inpMmol.value = mmol.toFixed(1);
    }
    const pct = Math.min(100, Math.max(0, ((Math.min(300, Math.max(40, glu)) - 40) / 260) * 100));
    glucosePin.style.left = `${pct.toFixed(1)}%`;

    glucoseBanner.className = "status-banner";
    if (glu < 54) {
      glucoseBanner.classList.add("chip-red");
      glucoseBanner.textContent = "🚨 Hạ đường huyết nghiêm trọng (< 54 mg/dL)";
    } else if (glu < 70) {
      glucoseBanner.classList.add("chip-red");
      glucoseBanner.textContent = "🚨 Hạ đường huyết (< 70 mg/dL) — Cần xử trí ngay";
    } else if (glu <= 130) {
      glucoseBanner.classList.add("chip-green");
      glucoseBanner.textContent = "✅ Trong mục tiêu an toàn (80 – 130 mg/dL)";
    } else if (glu <= 180) {
      glucoseBanner.classList.add("chip-amber");
      glucoseBanner.textContent = "⚠️ Hơi cao / Sau ăn (130 – 180 mg/dL)";
    } else if (glu <= 250) {
      glucoseBanner.classList.add("chip-amber");
      glucoseBanner.textContent = "⚠️ Đường huyết cao (181 – 250 mg/dL)";
    } else {
      glucoseBanner.classList.add("chip-red");
      glucoseBanner.textContent = "🚨 Tăng đường huyết rất cao (> 250 mg/dL)";
    }

    const w = readOptionalNumber(inpWeight);
    const hCm = readOptionalNumber(inpHeight);
    bmiBadge.className = "info-chip";
    if (w !== null && hCm !== null && hCm > 0) {
      const h = hCm / 100.0;
      const bmi = w / (h * h);
      if (bmi < 18.5) {
        bmiBadge.classList.add("chip-blue");
        bmiBadge.textContent = `BMI: ${bmi.toFixed(1)} kg/m² • Thiếu cân`;
      } else if (bmi < 23.0) {
        bmiBadge.classList.add("chip-green");
        bmiBadge.textContent = `BMI: ${bmi.toFixed(1)} kg/m² • Bình thường`;
      } else if (bmi < 25.0) {
        bmiBadge.classList.add("chip-amber");
        bmiBadge.textContent = `BMI: ${bmi.toFixed(1)} kg/m² • Thừa cân`;
      } else {
        bmiBadge.classList.add("chip-red");
        bmiBadge.textContent = `BMI: ${bmi.toFixed(1)} kg/m² • Béo phì`;
      }
    } else {
      bmiBadge.textContent = "⚪ Chưa đủ cân nặng / chiều cao để tính BMI";
    }

    const egfr = readOptionalNumber(inpEgfr);
    kidneyBadge.className = "info-chip";
    if (egfr === null) {
      kidneyBadge.textContent = "⚪ Chưa nhập eGFR — Bỏ trống (bấm Tính CKD-EPI hoặc nhập số)";
    } else if (egfr < 30) {
      kidneyBadge.classList.add("chip-red");
      kidneyBadge.textContent = `⛔ eGFR = ${egfr}: Suy thận nặng (Tránh Metformin)`;
    } else if (egfr < 60) {
      kidneyBadge.classList.add("chip-amber");
      kidneyBadge.textContent = `⚠️ eGFR = ${egfr}: Chức năng thận giảm nhẹ`;
    } else {
      kidneyBadge.classList.add("chip-green");
      kidneyBadge.textContent = `✅ eGFR = ${egfr}: Chức năng thận an toàn`;
    }
  }

  chkMissingA1c.addEventListener("change", () => {
    inpA1c.disabled = chkMissingA1c.checked;
    saveCurrentProfileState();
  });
  [inpGlucose, inpWeight, inpHeight, inpEgfr].forEach((el) => {
    el.addEventListener("input", () => {
      updateVitalsUI();
      saveCurrentProfileState();
    });
  });
  [inpA1c, inpAge, inpBp, inpMed].forEach((el) => {
    el.addEventListener("change", () => {
      saveCurrentProfileState();
      if (el === inpMed) refreshSchedule();
    });
  });
  document.getElementById("btn-apply-mmol")?.addEventListener("click", () => {
    const mmolVal = parseFloat(inpMmol.value) || 8.0;
    const mgdl = Math.min(420, Math.max(40, Math.round(mmolVal * 18.018)));
    inpGlucose.value = mgdl;
    updateVitalsUI();
    saveCurrentProfileState();
  });
  async function runCalcEgfr() {
    const creat = parseFloat(document.getElementById("inp-creat").value) || 90;
    const unit = document.getElementById("inp-creat-unit").value;
    const isMale = document.getElementById("inp-sex").value === "male";
    const age = parseInt(inpAge.value, 10) || 48;
    try {
      const res = await apiFetch("/api/diabetes/egfr", {
        method: "POST",
        body: JSON.stringify({ creatinine: creat, age, is_male: isMale, unit }),
      });
      inpEgfr.value = res.egfr;
      updateVitalsUI();
      saveCurrentProfileState();
      return res.egfr;
    } catch (err) {
      kidneyBadge.className = "info-chip chip-red";
      kidneyBadge.textContent = `Lỗi tính eGFR: ${err.message}`;
      return null;
    }
  }
  document.getElementById("btn-calc-egfr")?.addEventListener("click", runCalcEgfr);

  function collectPatientPayload() {
    const symptoms = Array.from(document.querySelectorAll("#symptoms-box input:checked")).map((c) => c.value);
    const w = readOptionalNumber(inpWeight);
    const h = readOptionalNumber(inpHeight);
    const ageVal = readOptionalNumber(inpAge);
    const bmi = (w !== null && h !== null && h > 0) ? Number((w / Math.pow(h / 100, 2)).toFixed(2)) : null;
    return {
      Glucose: parseFloat(inpGlucose.value) || 120,
      HbA1c: chkMissingA1c.checked ? null : readOptionalNumber(inpA1c),
      BMI: bmi,
      Age: ageVal !== null ? Math.round(ageVal) : null,
      BloodPressure: readOptionalNumber(inpBp),
      egfr: readOptionalNumber(inpEgfr),
      weight_kg: w,
      height_cm: h,
      Hypertension: document.getElementById("chk-htn").checked ? 1 : 0,
      HeartDisease: document.getElementById("chk-hd").checked ? 1 : 0,
      Smoking: document.getElementById("chk-smoke").checked ? 1 : 0,
      PhysicalActivity: document.getElementById("chk-active").checked ? 1 : 0,
      medication: document.getElementById("inp-med").value,
      symptoms,
    };
  }

  const chatMessages = document.getElementById("chat-messages");
  const chatForm = document.getElementById("chat-form");
  const chatInput = document.getElementById("chat-input");
  const btnSend = document.getElementById("btn-send");

  function cleanTextForSpeech(md) {
    return String(md || "")
      .replace(/[*_`>#]/g, " ")
      .replace(/\s+/g, " ")
      .trim();
  }

  let activeAudio = null;
  let activeUtterance = null;
  let voiceSpeakingNow = false;
  let activeAudioUrl = null;
  let ttsSessionId = 0;

  function splitSpeechChunks(text, maxLen = 175) {
    const clean = cleanTextForSpeech(text);
    if (!clean) return [];
    const rawSegments = clean.split(/(?<=[.!?;:\n])\s+/).filter(Boolean);
    const chunks = [];
    let current = "";

    const pushPiece = (piece) => {
      const p = String(piece || "").trim();
      if (!p) return;
      if (!current) {
        current = p;
      } else if (current.length + 1 + p.length <= maxLen) {
        current = `${current} ${p}`;
      } else {
        chunks.push(current);
        current = p;
      }
    };

    for (const seg of rawSegments) {
      if (seg.length <= maxLen) {
        pushPiece(seg);
        continue;
      }
      const subParts = seg.split(/(?<=,)\s+/).filter(Boolean);
      for (const sub of subParts) {
        if (sub.length <= maxLen) {
          pushPiece(sub);
          continue;
        }
        const words = sub.split(/\s+/).filter(Boolean);
        for (const w of words) {
          if (w.length <= maxLen) {
            pushPiece(w);
          } else {
            if (current) {
              chunks.push(current);
              current = "";
            }
            for (let i = 0; i < w.length; i += maxLen) {
              chunks.push(w.slice(i, i + maxLen));
            }
          }
        }
      }
    }
    if (current) chunks.push(current);
    return chunks;
  }

  function truncateSpeechCleanly(text, limit) {
    const s = cleanTextForSpeech(text);
    if (s.length <= limit) return s;
    const sliced = s.slice(0, limit);
    const cut = Math.max(sliced.lastIndexOf(". "), sliced.lastIndexOf("! "), sliced.lastIndexOf("? "));
    return (cut > limit * 0.4 ? sliced.slice(0, cut + 1) : sliced).trim();
  }

  function stopCurrentTts() {
    ttsSessionId += 1;
    if (activeAudio) {
      try {
        activeAudio.onended = null;
        activeAudio.onerror = null;
        activeAudio.pause();
        activeAudio.src = "";
      } catch (_e) {}
      activeAudio = null;
    }
    if (activeAudioUrl) {
      try { URL.revokeObjectURL(activeAudioUrl); } catch (_e) {}
      activeAudioUrl = null;
    }
    if ("speechSynthesis" in window) {
      window.speechSynthesis.cancel();
    }
    activeUtterance = null;
    voiceSpeakingNow = false;
  }

  async function fetchTtsChunkBlob(chunkText) {
    const resp = await fetch("/api/tts", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: chunkText }),
    });
    if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
    return resp.blob();
  }

  async function speakVietnameseAudio(text, onDone, maxChars = 5000) {
    const shortSpoken = truncateSpeechCleanly(text, maxChars);
    stopCurrentTts();
    if (!shortSpoken) {
      if (onDone) onDone();
      return;
    }

    const session = ttsSessionId;
    const chunks = splitSpeechChunks(shortSpoken, 175);
    if (!chunks.length) {
      if (onDone) onDone();
      return;
    }

    voiceSpeakingNow = true;

    const finish = () => {
      if (session !== ttsSessionId) return;
      voiceSpeakingNow = false;
      activeAudio = null;
      activeUtterance = null;
      if (activeAudioUrl) {
        try { URL.revokeObjectURL(activeAudioUrl); } catch (_e) {}
        activeAudioUrl = null;
      }
      if (onDone) onDone();
    };

    const speakChunkViaBrowserTts = (chunkText, onChunkDone) => {
      if (session !== ttsSessionId) return;
      if (!("speechSynthesis" in window)) {
        onChunkDone();
        return;
      }
      const voices = window.speechSynthesis.getVoices() || [];
      const viVoice = voices.find((v) => String(v.lang || "").toLowerCase().startsWith("vi"))
        || voices.find((v) => /vietnam|tiếng việt|hoaimy|namminh/i.test(v.name || ""));
      if (!viVoice) {
        onChunkDone();
        return;
      }
      const utter = new SpeechSynthesisUtterance(chunkText);
      utter.lang = "vi-VN";
      utter.rate = 0.98;
      utter.voice = viVoice;
      utter.onend = onChunkDone;
      utter.onerror = onChunkDone;
      activeUtterance = utter;
      window.speechSynthesis.speak(utter);
    };

    let prefetchedIdx = -1;
    let prefetchedPromise = null;
    const getChunkBlobPromise = (idx) => {
      if (prefetchedIdx === idx && prefetchedPromise) {
        return prefetchedPromise;
      }
      return fetchTtsChunkBlob(chunks[idx]);
    };

    const playChunk = async (idx) => {
      if (session !== ttsSessionId) return;
      if (idx >= chunks.length) {
        finish();
        return;
      }

      if (activeAudioUrl) {
        try { URL.revokeObjectURL(activeAudioUrl); } catch (_e) {}
        activeAudioUrl = null;
      }

      const advance = () => {
        if (session !== ttsSessionId) return;
        playChunk(idx + 1);
      };

      try {
        const blob = await getChunkBlobPromise(idx);
        if (session !== ttsSessionId) return;

        // Pre-fetch next chunk while current chunk plays for gapless reading
        if (idx + 1 < chunks.length) {
          prefetchedIdx = idx + 1;
          prefetchedPromise = fetchTtsChunkBlob(chunks[idx + 1]);
          prefetchedPromise.catch(() => {});
        }

        const blobUrl = URL.createObjectURL(blob);
        activeAudioUrl = blobUrl;
        const audio = new Audio(blobUrl);
        activeAudio = audio;
        audio.onended = advance;
        audio.onerror = () => speakChunkViaBrowserTts(chunks[idx], advance);
        await audio.play();
      } catch (_e) {
        if (session !== ttsSessionId) return;
        speakChunkViaBrowserTts(chunks[idx], advance);
      }
    };

    playChunk(0);
  }

  function appendBotMsg(res) {
    const div = document.createElement("div");
    div.className = "msg msg-bot";
    const bubbleClass = res.is_emergency ? "msg-bubble emergency" : "msg-bubble";
    const speakBtnHtml = `<button type="button" class="fb-btn btn-speak-msg" title="Nghe bác sĩ đọc câu trả lời bằng tiếng Việt">🔊 Nghe</button>`;
    const fbHtml = res.diag_out
      ? `<div class="msg-feedback-row">
           <span style="font-size:0.72rem;color:#64748b;">Tiện ích:</span>
           ${speakBtnHtml}
           <button type="button" class="fb-btn" data-score="1.0">👍 Hữu ích</button>
           <button type="button" class="fb-btn" data-score="0.0">👎 Chưa sát</button>
         </div>`
      : `<div class="msg-feedback-row">${speakBtnHtml}</div>`;
    div.innerHTML = `<div class="msg-avatar">🩺</div><div class="${bubbleClass}">${formatMarkdown(res.doctor_response)}${fbHtml}</div>`;

    const speakBtn = div.querySelector(".btn-speak-msg");
    speakBtn?.addEventListener("click", () => {
      if (speakBtn.dataset.speaking === "1") {
        stopCurrentTts();
        speakBtn.dataset.speaking = "0";
        speakBtn.textContent = "🔊 Nghe";
        return;
      }
      document.querySelectorAll(".btn-speak-msg").forEach((b) => {
        b.dataset.speaking = "0";
        b.textContent = "🔊 Nghe";
      });
      speakBtn.dataset.speaking = "1";
      speakBtn.textContent = "⏹️ Dừng đọc";
      speakVietnameseAudio(res.doctor_response, () => {
        speakBtn.dataset.speaking = "0";
        speakBtn.textContent = "🔊 Nghe";
      });
    });

    div.querySelectorAll(".fb-btn[data-score]").forEach((b) => {
      b.addEventListener("click", async () => {
        const score = parseFloat(b.dataset.score);
        try {
          await apiFetch("/api/feedback", {
            method: "POST",
            body: JSON.stringify({ score }),
          });
          div.querySelectorAll(".fb-btn[data-score]").forEach((x) => x.classList.remove("voted"));
          b.classList.add("voted");
        } catch (_e) {}
      });
    });
    chatMessages.appendChild(div);
    chatMessages.scrollTop = chatMessages.scrollHeight;
  }

  // Voice Command Agent (Điều khiển rảnh tay toàn app + Chống dội âm Echo Loop)
  const btnVoiceInput = document.getElementById("btn-voice-input");
  const btnGlobalVoice = document.getElementById("btn-global-voice");
  const btnVoiceHandsFree = document.getElementById("btn-voice-handsfree");
  const voiceStatusBar = document.getElementById("voice-status-bar");
  const globalVoiceStatus = document.getElementById("global-voice-status");
  const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
  let activeRecognition = null;
  let handsFreeMode = false;
  let pendingVoiceSlot = null; // "compare" | "lookup" | "logbook" | null

  function setVoiceStatus(msg, isListening = false) {
    if (globalVoiceStatus && msg) {
      globalVoiceStatus.innerHTML = msg;
    }
    const barEl = document.getElementById("global-voice-bar");
    if (barEl) {
      barEl.style.background = isListening ? "rgba(255, 241, 242, 0.96)" : "rgba(255, 255, 255, 0.94)";
      barEl.style.borderColor = isListening ? "#fca5a5" : "#bae6fd";
    }
    if (!voiceStatusBar) return;
    if (!msg) {
      voiceStatusBar.style.display = "none";
      return;
    }
    voiceStatusBar.style.display = "flex";
    voiceStatusBar.innerHTML = `<span>${msg}</span>`;
    voiceStatusBar.style.background = isListening ? "#fff1f2" : "#f0f9ff";
  }

  function normalizeVoiceText(raw) {
    let s = String(raw || "").trim();
    s = s.replace(/(\d+)\s*(?:phẩy|chấm)\s*(\d+)/gi, "$1.$2");
    s = s.replace(/(\d+)\s*(?:giờ|h)\s*rưỡi/gi, "$1 giờ 30");
    s = s.replace(/\s+/g, " ").trim();
    return s;
  }

  function openCareSubTab(target) {
    switchTab("diabetes");
    document.querySelectorAll("#care-tabs .care-tab").forEach((b) => b.classList.toggle("active", b.dataset.ctab === target));
    document.querySelectorAll(".care-pane").forEach((p) => p.classList.toggle("active", p.id === `cpane-${target}`));
    if ((target === "food" || target === "plan") && !toolsMetaLoaded) loadDiabetesToolsMeta();
    if (target === "schedule") refreshSchedule();
    document.querySelector(".care-hub")?.scrollIntoView({ behavior: "smooth", block: "center" });
  }

  function stopAllVoiceIO(disableHandsFree = false) {
    if (disableHandsFree) {
      handsFreeMode = false;
      btnVoiceHandsFree?.classList.remove("active");
    }
    stopCurrentTts();
    document.querySelectorAll(".btn-speak-msg").forEach((b) => {
      b.dataset.speaking = "0";
      b.textContent = "🔊 Nghe";
    });
    if (activeRecognition) {
      try { activeRecognition.stop(); } catch (_e) {}
    }
  }

  function speakVoiceReply(text, restartMicAfter = false, fullSpeech = false) {
    const limit = fullSpeech ? 5000 : 600;
    const shortSpoken = truncateSpeechCleanly(text, limit);
    if (!shortSpoken) {
      if (restartMicAfter && handsFreeMode) {
        setTimeout(startVoiceRecognition, 450);
      }
      return;
    }
    if (activeRecognition) {
      try { activeRecognition.stop(); } catch (_e) {}
    }
    speakVietnameseAudio(shortSpoken, () => {
      if (restartMicAfter && handsFreeMode) {
        setTimeout(() => {
          if (handsFreeMode && !voiceSpeakingNow) startVoiceRecognition();
        }, 450);
      }
    }, limit);
  }

  function stripViAccents(str) {
    return String(str || "")
      .normalize("NFKD")
      .replace(/[\u0300-\u036f]/g, "")
      .replace(/đ/g, "d")
      .replace(/Đ/g, "D")
      .toLowerCase();
  }

  function hasCmd(noAccText, phrases) {
    return phrases.some((p) => {
      const esc = p.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
      return new RegExp(`(?:^|[^a-z0-9])${esc}(?:$|[^a-z0-9])`, "i").test(noAccText);
    });
  }

  function cleanFoodEntity(raw) {
    return String(raw || "")
      .replace(/\b(?:giúp tôi|giúp mình|hộ tôi|hộ mình|món nào tốt hơn|món nào hơn|cái nào tốt hơn|tốt hơn|thân thiện hơn|hơn không|không|với nhau|nhé|đi)\b/gi, "")
      .replace(/[?.!,]+$/g, "")
      .trim();
  }

  function getCurrentVoiceContext() {
    if (typeof document === "undefined") return { mainTab: "tab-diabetes", careTab: "cpane-logbook" };
    return {
      mainTab: document.querySelector(".tab-panel.active")?.id || "tab-diabetes",
      careTab: document.querySelector(".care-pane.active")?.id || "cpane-logbook",
    };
  }

  function extractSpokenNote(rawText) {
    const m = String(rawText || "").match(/(?:ghi chú|chú thích|lưu ý)\s*(?:là|:)?\s*(.+)$/i);
    return m ? m[1].replace(/[.,]+$/, "").trim() : "";
  }

  function parseSpokenDateYmd(rawLow, noAcc) {
    const today = new Date();
    const fmt = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
    if (hasCmd(noAcc, ["hom nay"])) return fmt(today);
    if (hasCmd(noAcc, ["hom qua"])) return fmt(new Date(Date.now() - 86400000));
    const agoM = noAcc.match(/(\d+)\s*ngay\s*truoc/i);
    if (agoM) return fmt(new Date(Date.now() - parseInt(agoM[1], 10) * 86400000));
    const viM = noAcc.match(/ngay\s*(\d{1,2})\s*thang\s*(\d{1,2})(?:\s*(?:nam\s*)?(\d{4}))?/i);
    const slashM = rawLow.match(/(\d{1,2})\s*[/-]\s*(\d{1,2})(?:\s*[/-]\s*(\d{2,4}))?/);
    const m = viM || slashM;
    if (m) {
      const dd = Math.min(31, Math.max(1, parseInt(m[1], 10)));
      const mm = Math.min(12, Math.max(1, parseInt(m[2], 10)));
      let yy = m[3] ? parseInt(m[3], 10) : today.getFullYear();
      if (yy < 100) yy += 2000;
      const cand = new Date(yy, mm - 1, dd);
      if (!m[3] && cand.getTime() > today.getTime() + 86400000) cand.setFullYear(yy - 1);
      return fmt(cand);
    }
    return "";
  }

  function parseVitalsFieldsFromSpeech(text, noAcc) {
    const res = { changedKeys: [], symptomsToSet: {} };

    const gM = noAcc.match(/(?:duong huyet|glucose|duong mau)\s*(?:la|muc|khoang|:)?\s*(\d+(?:\.\d+)?)\s*(mmol|milimol|mili mol|mg)?/i);
    if (gM) {
      const val = parseFloat(gM[1]);
      if (!Number.isNaN(val)) {
        const isMmol = Boolean(gM[2] && /m/i.test(gM[2]) && !/mg/i.test(gM[2])) || val < 35;
        res.glucoseRaw = val;
        res.glucoseIsMmol = isMmol;
        res.glucose = isMmol ? Math.min(420, Math.max(40, Math.round(val * 18.018))) : Math.min(420, Math.max(40, Math.round(val)));
        res.changedKeys.push("glucose");
      }
    }

    if (/chua co(?:\s*ket qua)?\s*(?:hba1c|a1c)/i.test(noAcc)) {
      res.missingHba1c = true;
      res.changedKeys.push("hba1c");
    } else {
      const a1cM = noAcc.match(/(?:hba1c|a1c|duong trung binh)\s*(?:la|muc|:)?\s*(\d+(?:\.\d+)?)/i);
      if (a1cM) {
        res.hba1c = Math.min(16, Math.max(4, parseFloat(a1cM[1])));
        res.missingHba1c = false;
        res.changedKeys.push("hba1c");
      }
    }

    const wM = noAcc.match(/(?:can nang|nang)\s*(?:la|khoang|:)?\s*(\d+(?:\.\d+)?)\s*(?:kg|ky|can)?/i);
    if (wM) {
      res.weight = Math.min(180, Math.max(30, parseFloat(wM[1])));
      res.changedKeys.push("weight");
    }

    const hMeterM = noAcc.match(/(?:chieu cao|cao)\s*(?:la|:)?\s*1\s*(?:m|met)\s*(\d{1,2})/i);
    const hCmM = noAcc.match(/(?:chieu cao|cao)\s*(?:la|:)?\s*(\d{3}(?:\.\d+)?)\s*(?:cm|xang)?/i);
    if (hMeterM) {
      const sub = hMeterM[1].length === 1 ? parseInt(hMeterM[1], 10) * 10 : parseInt(hMeterM[1], 10);
      res.height = Math.min(210, Math.max(120, 100 + sub));
      res.changedKeys.push("height");
    } else if (hCmM) {
      res.height = Math.min(210, Math.max(120, parseFloat(hCmM[1])));
      res.changedKeys.push("height");
    }

    const ageM = noAcc.match(/(?:tuoi\s*(?:la|:)?\s*(\d{1,2})|(\d{1,2})\s*tuoi)/i);
    if (ageM) {
      const aVal = parseInt(ageM[1] || ageM[2], 10);
      if (aVal >= 18 && aVal <= 95) {
        res.age = aVal;
        res.changedKeys.push("age");
      }
    }

    const egfrM = noAcc.match(/(?:egfr|loc cau than|do loc than|chuc nang than)\s*(?:la|muc|:)?\s*(\d+(?:\.\d+)?)/i);
    if (egfrM) {
      res.egfr = Math.min(130, Math.max(10, Math.round(parseFloat(egfrM[1]))));
      res.changedKeys.push("egfr");
    }

    const bpM = noAcc.match(/(?:huyet ap(?:\s*tam thu)?)\s*(?:la|muc|:)?\s*(\d{2,3})/i);
    if (bpM) {
      res.bp = Math.min(220, Math.max(70, parseInt(bpM[1], 10)));
      res.changedKeys.push("bp");
    }

    if (/chua dung thuoc|khong dung thuoc/i.test(noAcc)) {
      res.med = "";
      res.changedKeys.push("med");
    } else if (/\bmetformin\b/i.test(noAcc)) {
      res.med = "Metformin";
      res.changedKeys.push("med");
    } else if (/\bempagliflozin\b|\bsglt2\b/i.test(noAcc)) {
      res.med = "Empagliflozin (SGLT2i)";
      res.changedKeys.push("med");
    } else if (/\bgliclazide\b|\bsulfonylurea\b/i.test(noAcc)) {
      res.med = "Gliclazide (Sulfonylurea)";
      res.changedKeys.push("med");
    } else if (/\binsulin\b/i.test(noAcc)) {
      res.med = "Insulin";
      res.changedKeys.push("med");
    }

    if (/(?:khong|het|bo)\s*(?:bi\s*)?(?:tang|cao)\s*huyet ap/i.test(noAcc)) {
      res.htn = false;
      res.changedKeys.push("htn");
    } else if (/(?:tang|cao)\s*huyet ap/i.test(noAcc)) {
      res.htn = true;
      res.changedKeys.push("htn");
    }

    if (/(?:khong|het|bo)\s*(?:bi\s*)?benh tim/i.test(noAcc)) {
      res.hd = false;
      res.changedKeys.push("hd");
    } else if (/benh tim|suy tim/i.test(noAcc)) {
      res.hd = true;
      res.changedKeys.push("hd");
    }

    if (/khong hut thuoc|bo hut thuoc/i.test(noAcc)) {
      res.smoke = false;
      res.changedKeys.push("smoke");
    } else if (/hut thuoc/i.test(noAcc)) {
      res.smoke = true;
      res.changedKeys.push("smoke");
    }

    if (/it van dong|khong van dong|luoi van dong/i.test(noAcc)) {
      res.active = false;
      res.changedKeys.push("active");
    } else if (/van dong deu|tap the duc deu|co van dong/i.test(noAcc)) {
      res.active = true;
      res.changedKeys.push("active");
    }

    if (/khong co trieu chung|xoa(?:\s*het)?\s*trieu chung|het trieu chung/i.test(noAcc)) {
      res.clearSymptoms = true;
      res.changedKeys.push("symptoms");
    } else {
      const symMap = [
        ["khat nuoc|khat nhieu", "Khát nước nhiều"],
        ["tieu nhieu|di tieu nhieu", "Tiểu nhiều lần"],
        ["nhin mo|mo mat", "Nhìn mờ"],
        ["te bi|te chan|te tay", "Tê bì chân tay"],
        ["va mo hoi|do mo hoi", "Vã mồ hôi lạnh"],
        ["run tay|run chan", "Run tay chân"],
        ["met moi", "Mệt mỏi"],
        ["buon non", "Buồn nôn"],
      ];
      for (const [pat, label] of symMap) {
        if (new RegExp(`(?:het|khong|bo)\\s*(?:${pat})`, "i").test(noAcc)) {
          res.symptomsToSet[label] = false;
          res.changedKeys.push(`sym:${label}`);
        } else if (new RegExp(`(?:${pat})`, "i").test(noAcc)) {
          res.symptomsToSet[label] = true;
          res.changedKeys.push(`sym:${label}`);
        }
      }
    }

    return res;
  }

  function parseDirectionValue(fragment) {
    if (!fragment) return "";
    if (/dong\s*-?\s*nam/i.test(fragment)) return "Đông - Nam";
    if (/dong\s*-?\s*bac/i.test(fragment)) return "Đông - Bắc";
    if (/tay\s*-?\s*nam/i.test(fragment)) return "Tây - Nam";
    if (/tay\s*-?\s*bac/i.test(fragment)) return "Tây - Bắc";
    if (/\bdong\b/i.test(fragment)) return "Đông";
    if (/\btay\b/i.test(fragment)) return "Tây";
    if (/\bnam\b/i.test(fragment)) return "Nam";
    if (/\bbac\b/i.test(fragment)) return "Bắc";
    return "";
  }

  function parseHousingFieldsFromSpeech(noAcc) {
    const out = { changedKeys: [] };
    if (/nha pho 75/i.test(noAcc)) out.preset = "townhouse";
    else if (/nha ngo 45/i.test(noAcc)) out.preset = "alley";
    else if (/biet thu 160/i.test(noAcc)) out.preset = "villa";

    const areaM = noAcc.match(/(?:dien tich|rong)\s*(?:la|:)?\s*(\d+(?:\.\d+)?)\s*(?:m2|met vuong|met|m)?/i)
      || noAcc.match(/(\d+(?:\.\d+)?)\s*(?:m2|met vuong)/i);
    if (areaM) { out.area = parseFloat(areaM[1]); out.changedKeys.push("area"); }

    const frontM = noAcc.match(/mat tien\s*(?:la|:)?\s*(\d+(?:\.\d+)?)/i);
    if (frontM) { out.frontage = parseFloat(frontM[1]); out.changedKeys.push("frontage"); }

    const roadM = noAcc.match(/(?:duong vao|ngo vao|ngo rong|ngo|hem)\s*(?:la|rong|:)?\s*(\d+(?:\.\d+)?)/i);
    if (roadM) { out.road = parseFloat(roadM[1]); out.changedKeys.push("road"); }

    const floorM = noAcc.match(/(\d{1,2})\s*tang|so tang\s*(\d{1,2})/i);
    if (floorM) { out.floors = parseInt(floorM[1] || floorM[2], 10); out.changedKeys.push("floors"); }

    const bedM = noAcc.match(/(\d{1,2})\s*(?:phong ngu|pn)|phong ngu\s*(\d{1,2})/i);
    if (bedM) { out.bed = parseInt(bedM[1] || bedM[2], 10); out.changedKeys.push("bed"); }

    const bathM = noAcc.match(/(\d{1,2})\s*(?:ve sinh|wc|toilet|nha tam|phong tam)|ve sinh\s*(\d{1,2})/i);
    if (bathM) { out.bath = parseInt(bathM[1] || bathM[2], 10); out.changedKeys.push("bath"); }

    const dirM = noAcc.match(/(?:huong nha|huong)\s*(?:la|:)?\s*((?:dong|tay|nam|bac)(?:\s*-?\s*(?:nam|bac))?)/i);
    if (dirM) {
      const d = parseDirectionValue(dirM[1]);
      if (d) { out.dir = d; out.changedKeys.push("dir"); }
    }
    const balM = noAcc.match(/ban cong\s*(?:huong)?\s*(?:la|:)?\s*((?:dong|tay|nam|bac)(?:\s*-?\s*(?:nam|bac))?|chua ro)/i);
    if (balM) {
      const b = /chua ro/i.test(balM[1]) ? "Unknown" : parseDirectionValue(balM[1]);
      if (b) { out.balcony = b; out.changedKeys.push("balcony"); }
    }

    if (/so do|so hong|co so/i.test(noAcc)) { out.legal = "Have certificate"; out.changedKeys.push("legal"); }
    else if (/hop dong mua ban/i.test(noAcc)) { out.legal = "Sale contract"; out.changedKeys.push("legal"); }
    else if (/chua co so|dang cap nhat phap ly/i.test(noAcc)) { out.legal = "Unknown"; out.changedKeys.push("legal"); }

    if (/noi that day du|full noi that|du noi that/i.test(noAcc)) { out.furn = "Full"; out.changedKeys.push("furn"); }
    else if (/noi that co ban/i.test(noAcc)) { out.furn = "Basic"; out.changedKeys.push("furn"); }
    else if (/nha tho|khong noi that/i.test(noAcc)) { out.furn = "Unknown"; out.changedKeys.push("furn"); }

    return out;
  }

  function parseTelcoFieldsFromSpeech(noAcc) {
    const out = { changedKeys: [] };
    if (/de roi mang|nguy co cao/i.test(noAcc) && !/\d/.test(noAcc)) out.preset = "risk";
    else if (/khach hang gan bo|trung thanh/i.test(noAcc) && !/\d/.test(noAcc)) out.preset = "loyal";

    const tenM = noAcc.match(/(?:tham nien|gan bo|dung)\s*(?:la|:)?\s*(\d{1,2})\s*(?:thang)?/i)
      || noAcc.match(/(\d{1,2})\s*thang/i);
    if (tenM) { out.tenure = parseInt(tenM[1], 10); out.changedKeys.push("tenure"); }

    const chgM = noAcc.match(/(?:cuoc|tien cuoc|phi hang thang)\s*(?:la|:)?\s*(\d+(?:\.\d+)?)\s*(?:do|usd)?/i)
      || noAcc.match(/(\d+(?:\.\d+)?)\s*(?:do|usd)/i);
    if (chgM) { out.charge = parseFloat(chgM[1]); out.changedKeys.push("charge"); }

    if (/2 nam|hai nam/i.test(noAcc)) { out.contract = "Two year"; out.changedKeys.push("contract"); }
    else if (/1 nam|mot nam/i.test(noAcc)) { out.contract = "One year"; out.changedKeys.push("contract"); }
    else if (/tung thang|theo thang|hang thang/i.test(noAcc)) { out.contract = "Month-to-month"; out.changedKeys.push("contract"); }

    if (/cap quang|fiber/i.test(noAcc)) { out.internet = "Fiber optic"; out.changedKeys.push("internet"); }
    else if (/cap dong|dsl/i.test(noAcc)) { out.internet = "DSL"; out.changedKeys.push("internet"); }
    else if (/khong dung internet|khong internet/i.test(noAcc)) { out.internet = "No"; out.changedKeys.push("internet"); }

    if (/chuyen khoan/i.test(noAcc)) { out.pay = "Bank transfer (automatic)"; out.changedKeys.push("pay"); }
    else if (/the tin dung/i.test(noAcc)) { out.pay = "Credit card (automatic)"; out.changedKeys.push("pay"); }
    else if (/buu dien/i.test(noAcc)) { out.pay = "Mailed check"; out.changedKeys.push("pay"); }
    else if (/sec dien tu/i.test(noAcc)) { out.pay = "Electronic check"; out.changedKeys.push("pay"); }

    if (/(?:khong|chua)\s*(?:dung\s*)?bao mat/i.test(noAcc)) { out.sec = "No"; out.changedKeys.push("sec"); }
    else if (/co(?:\s*dung)?\s*bao mat/i.test(noAcc)) { out.sec = "Yes"; out.changedKeys.push("sec"); }

    if (/(?:khong|chua)\s*(?:dung\s*)?ho tro/i.test(noAcc)) { out.tech = "No"; out.changedKeys.push("tech"); }
    else if (/co(?:\s*dung)?\s*ho tro/i.test(noAcc)) { out.tech = "Yes"; out.changedKeys.push("tech"); }

    return out;
  }

  function parseRxFieldsFromSpeech(text, rawMedText) {
    let rest = String(rawMedText || text || "").trim();
    const note = extractSpokenNote(rest);
    if (note) {
      rest = rest.replace(/(?:ghi chú|chú thích|lưu ý)\s*(?:là|:)?\s*.+$/i, "").trim();
    }

    let dose = "1 viên";
    const doseM = rest.match(/(\d+(?:\.\d+)?|nửa)\s*(viên|đơn vị|ống|gói|ml)/i);
    if (doseM) {
      dose = `${doseM[1]} ${doseM[2]}`.trim();
      rest = rest.replace(doseM[0], " ").replace(/liều(?:\s*lượng)?/i, " ");
    }

    let hh = 7, mm = 15, foundTime = false;
    const tMatch = rest.match(/(?:lúc|vào lúc|giờ)?\s*(\d{1,2})\s*(?:giờ|h|:)\s*(\d{1,2})?/i);
    if (tMatch) {
      foundTime = true;
      hh = parseInt(tMatch[1], 10);
      mm = tMatch[2] ? parseInt(tMatch[2], 10) : 0;
      if (/tối|đêm|chiều/i.test(rest) && hh < 12) hh += 12;
      rest = rest.replace(tMatch[0], " ").replace(/(?:vào lúc|lúc|sáng|trưa|chiều|tối|đêm)/gi, " ");
    }
    const time = `${String(Math.min(23, hh)).padStart(2, "0")}:${String(Math.min(59, mm)).padStart(2, "0")}`;

    let relation = "Trong hoặc ngay sau ăn";
    if (/trước ăn/i.test(text)) relation = "Trước ăn 20–30 phút";
    else if (/ngủ/i.test(text)) relation = "Trước khi đi ngủ";
    else if (/nhiều nước|buổi sáng/i.test(text)) relation = "Buổi sáng kèm cốc nước đầy";

    rest = rest
      .replace(/(?:trước ăn(?:\s*\d+(?:-\d+)?\s*phút)?|trong hoặc ngay sau ăn|sau ăn|trước khi đi ngủ|kèm nhiều nước)/gi, " ")
      .replace(/\s+/g, " ")
      .replace(/[,;.-]+$/, "")
      .trim();

    return { name: rest, dose, time, foundTime, relation, note };
  }

  function classifyVoiceAction(rawTranscript, currentPendingSlot, activeCtx = getCurrentVoiceContext()) {
    const text = normalizeVoiceText(rawTranscript);
    const low = text.toLowerCase();
    const noAcc = stripViAccents(low);
    const mainTab = activeCtx?.mainTab || "tab-diabetes";
    const careTab = activeCtx?.careTab || "cpane-logbook";

    // 1. Dừng / Tắt mic
    if (hasCmd(noAcc, ["dung lai", "tat mic", "tat ranh tay", "im lang", "ngung nghe", "ngung doc", "dung doc", "thoi khong noi"])) {
      return { action: "stop", text };
    }

    // 1B. Multi-turn slot khi vừa mở một tab ở câu trước
    const hasGlobalJump = hasCmd(noAcc, ["ho so", "dinh gia", "chung khoan", "rui ro", "so tay", "tai kham", "thuc don", "di cho", "lich 24h", "lich 24 gio", "quay ve tieu duong"]);
    if (!hasGlobalJump) {
      if (currentPendingSlot === "compare") {
        const slotMatch = low.match(/(.+?)\s+(?:với|và|hay|vs)\s+(.+)/i);
        if (slotMatch) {
          const a = cleanFoodEntity(slotMatch[1].replace(/^(?:so sánh|món)\s+/i, ""));
          const b = cleanFoodEntity(slotMatch[2]);
          if (a && b) return { action: "food_compare", text, dishA: a, dishB: b };
        }
      } else if (currentPendingSlot === "logbook" && /\d/.test(noAcc)) {
        const numMatch = low.match(/(\d+(?:\.\d+)?)/);
        if (numMatch) {
          return { action: "logbook_save", text, noAcc, val: parseFloat(numMatch[1]), note: extractSpokenNote(text) };
        }
      }
    }

    // 2. Hồ sơ gia đình & Chat / KPI / Kịch bản nhanh
    const profM = noAcc.match(/(?:ho so|chuyen sang|doi sang)\s*(?:cua\s*)?(bo|me|ban than)/i);
    if (profM) {
      return { action: "profile", text, target: profM[1].toLowerCase() };
    }
    if (hasCmd(noAcc, ["lam moi chat", "xoa doan chat", "xoa cuoc tro chuyen", "lam moi phong kham"])) {
      return { action: "chat_clear", text };
    }
    if (hasCmd(noAcc, ["kich ban suy than", "thu suy than", "tinh huong suy than"])) {
      return { action: "preset_renal", text };
    }
    if (hasCmd(noAcc, ["kich ban tut duong", "thu tut duong", "tinh huong tut duong"])) {
      return { action: "preset_hypo", text };
    }
    if (hasCmd(noAcc, ["doc ket qua nguy co", "nguy co bao nhieu", "chi so nguy co", "doc kpi", "ket qua du doan tieu duong"])) {
      return { action: "kpi_read", text };
    }

    // 3. Creatinine -> Tính eGFR tự động
    const creatM = noAcc.match(/(?:creatinine|creatinin)\s*(?:la|:)?\s*(\d+(?:\.\d+)?)\s*(mg|umol|micromol)?/i);
    if (creatM) {
      return {
        action: "egfr_calc",
        text,
        creat: parseFloat(creatM[1]),
        unit: creatM[2] && /mg/i.test(creatM[2]) ? "mg/dL" : "µmol/L",
        sex: /\bnu\b|phu nu|gioi tinh nu/i.test(noAcc) ? "female" : (/\bnam\b|dan ong/i.test(noAcc) ? "male" : ""),
      };
    }

    // 4. Checklist thói quen hàng ngày (phân biệt với "đánh dấu xong cữ thuốc" của Lịch 24h)
    if (hasCmd(noAcc, ["hoan thanh cu", "danh dau xong", "xong cu"]) && !hasCmd(noAcc, ["checklist", "thoi quen"])) {
      return { action: "cal_mark_done", text, noAcc };
    }
    if (hasCmd(noAcc, ["danh dau", "hoan thanh het", "bo het checklist", "tich vao", "da uong thuoc", "da do duong huyet", "da an rau", "da di bo", "da uong du nuoc", "da kiem tra ban chan"])) {
      return { action: "checklist_update", text, noAcc };
    }

    // 5. Lịch Tái khám (điền ngày khám gần nhất / đọc / xuất .ics)
    if (hasCmd(noAcc, ["xuat lich tai kham", "tai lich tai kham"])) {
      return { action: "checkups_export", text };
    }
    const parsedCheckupDate = parseSpokenDateYmd(low, noAcc);
    if (parsedCheckupDate && (careTab === "cpane-checkups" || hasCmd(noAcc, ["tai kham", "kham mat", "day mat", "mo mau", "xet nghiem", "cap nhat ngay kham", "vua kham"]))) {
      return { action: "checkup_update", text, noAcc, dateYmd: parsedCheckupDate };
    }
    if (hasCmd(noAcc, ["tai kham", "xet nghiem dinh ky", "lich kham"])) {
      if (hasCmd(noAcc, ["doc", "noi"])) return { action: "checkups_read", text };
      return { action: "checkups_tab", text };
    }

    // 6. Định giá Nhà Việt Nam (đọc báo cáo / tự điền từng trường hoặc tất cả + định giá)
    if (hasCmd(noAcc, ["doc ket qua dinh gia", "doc gia nha", "doc bao cao nha", "doc yeu to anh huong"]) || (mainTab === "tab-housing" && hasCmd(noAcc, ["doc bao cao", "doc ket qua"]))) {
      return { action: "housing_read", text };
    }
    const housingFields = parseHousingFieldsFromSpeech(noAcc);
    if (
      housingFields.preset
      || (
        housingFields.changedKeys.length >= 1
        && (mainTab === "tab-housing" || (!hasCmd(noAcc, ["tieu duong", "duong huyet", "hba1c", "thuc don"]) && hasCmd(noAcc, ["nha", "dien tich", "mat tien", "duong vao", "so tang", "phong ngu", "ve sinh", "huong nha", "ban cong", "so do", "so hong", "noi that", "dinh gia"])))
      )
    ) {
      return { action: "housing_fill_predict", text, noAcc, fields: housingFields };
    }
    if (hasCmd(noAcc, ["dinh gia ngay", "tinh gia nha"]) || (mainTab === "tab-housing" && hasCmd(noAcc, ["dinh gia", "tinh gia"]))) {
      return { action: "housing_predict", text };
    }
    if (hasCmd(noAcc, ["dinh gia nha", "bat dong san", "gia nha", "dinh gia"]) && !hasCmd(noAcc, ["tieu duong"])) {
      return { action: "housing_tab", text };
    }

    // 7. Thị trường Chứng khoán & Vàng (làm mới / đọc bảng giá / hỏi phân tích)
    if (hasCmd(noAcc, ["lam moi thi truong", "xoa chat thi truong"]) || (mainTab === "tab-market" && hasCmd(noAcc, ["lam moi", "xoa chat"]))) {
      return { action: "market_clear", text };
    }
    if (hasCmd(noAcc, ["doc bang gia", "doc gia vang", "doc gia co phieu", "bang gia thi truong"]) || (mainTab === "tab-market" && hasCmd(noAcc, ["doc gia", "doc bang"]))) {
      return { action: "market_read_quotes", text };
    }
    const mktM = noAcc.match(/(?:^|\s)(?:phan tich|xem)\s+(vang|fpt|hpg|vcb)(?:$|\s)/i);
    if (mktM) return { action: "market_ask", text, symbol: mktM[1].toUpperCase() };
    const isMarketTopic = hasCmd(noAcc, ["gia vang", "vang sjc", "xau", "fpt", "hpg", "vcb", "vn30", "dung quat", "casa", "co phieu", "thi truong vang", "fed", "dxy"])
      || (mainTab === "tab-market" && !hasCmd(noAcc, ["tieu duong", "duong huyet", "nha", "telco", "roi mang", "thuc don", "so tay", "lich 24", "tai kham"]) && !hasCmd(noAcc, ["mo chung khoan", "mo thi truong"]));
    if (isMarketTopic) {
      return { action: "market_free_ask", text, noAcc };
    }
    if (hasCmd(noAcc, ["chung khoan", "thi truong"])) return { action: "market_tab", text };

    // 8. Rủi ro Khách hàng Telco (đọc kết quả / tự điền từng trường hoặc tất cả + dự báo)
    if (hasCmd(noAcc, ["doc ket qua roi mang", "doc de xuat giu chan"]) || (mainTab === "tab-telco" && hasCmd(noAcc, ["doc bao cao", "doc ket qua", "doc de xuat"]))) {
      return { action: "telco_read", text };
    }
    const telcoFields = parseTelcoFieldsFromSpeech(noAcc);
    if (
      telcoFields.preset
      || (telcoFields.changedKeys.length >= 1 && (mainTab === "tab-telco" || hasCmd(noAcc, ["khach hang", "thue bao", "tham nien", "cuoc", "hop dong", "cap quang", "cap dong", "bao mat", "roi mang", "vien thong", "telco"])))
    ) {
      return { action: "telco_fill_predict", text, noAcc, fields: telcoFields };
    }
    if (hasCmd(noAcc, ["danh gia roi mang", "kiem tra roi mang"]) || (mainTab === "tab-telco" && hasCmd(noAcc, ["danh gia", "du bao", "kiem tra"]))) {
      return { action: "telco_predict", text };
    }
    if (hasCmd(noAcc, ["rui ro khach hang", "roi mang", "vien thong", "telco"])) return { action: "telco_tab", text };
    if (hasCmd(noAcc, ["quay ve tieu duong", "mo tieu duong", "trang chu", "phong kham"])) return { action: "diabetes_tab", text };

    // 9. Sổ tay đường huyết (xóa dòng / đặt lại / điền từng ô / lưu ngay / đọc)
    if (hasCmd(noAcc, ["dat lai mau so tay", "dat lai so tay", "reset so tay"])) {
      return { action: "logbook_reset", text };
    }
    if (hasCmd(noAcc, ["xoa lan do vua roi", "xoa dong dau so tay", "xoa lan do cuoi", "xoa dong so tay"])) {
      return { action: "logbook_delete_last", text };
    }
    if (careTab === "cpane-logbook" && mainTab === "tab-diabetes" && hasCmd(noAcc, ["luu vao so tay", "bam luu so", "luu lan do"]) && !/\d/.test(noAcc)) {
      return { action: "logbook_submit_current", text };
    }
    if (careTab === "cpane-logbook" && mainTab === "tab-diabetes" && !hasCmd(noAcc, ["ghi so", "luu so", "nhap so", "ghi nhan", "do duoc"])) {
      const onlyField = {};
      const valFieldM = noAcc.match(/gia tri(?:\s*do)?\s*(?:la|:)?\s*(\d+(?:\.\d+)?)/i);
      if (valFieldM) onlyField.val = parseFloat(valFieldM[1]);
      if (hasCmd(noAcc, ["don vi mmol", "don vi milimol", "don vi mili mol"]) || /^milimol$|^mmol$/i.test(noAcc.trim())) onlyField.unit = "mmol/L";
      else if (hasCmd(noAcc, ["don vi mg", "don vi mờ gờ"])) onlyField.unit = "mg/dL";
      if (hasCmd(noAcc, ["thoi diem sau an", "boi canh sau an"])) onlyField.ctx = "Sau ăn 2 giờ";
      else if (hasCmd(noAcc, ["thoi diem luc doi", "boi canh luc doi"])) onlyField.ctx = "Lúc đói sáng";
      else if (hasCmd(noAcc, ["thoi diem truoc toi", "thoi diem bua toi"])) onlyField.ctx = "Trước bữa tối";
      else if (hasCmd(noAcc, ["thoi diem truoc khi ngu", "thoi diem di ngu"])) onlyField.ctx = "Trước khi ngủ";
      const pureNote = extractSpokenNote(text);
      if (pureNote && !/\d/.test(noAcc.replace(stripViAccents(pureNote), ""))) onlyField.note = pureNote;

      if (Object.keys(onlyField).length > 0 && !/^(?:\d+(?:\.\d+)?)\s*(?:sau an|luc doi|truoc)/i.test(noAcc)) {
        return { action: "logbook_field", text, field: onlyField };
      }
    }

    const isDoctorQuestion = hasCmd(noAcc, ["la sao", "lam gi", "phai lam sao", "nhu the nao", "co sao khong", "nguy hiem khong", "duoc khong", "tot khong", "xem giup", "tu van giup", "bac si oi"]) || /\?$/.test(text);
    const isMultiVitalsText = hasCmd(noAcc, ["hba1c", "a1c", "can nang", "chieu cao", "tuoi", "egfr", "huyet ap", "nhin mo", "te bi", "dien chi so", "nhap chi so", "cap nhat chi so", "chinh chi so", "dien duong huyet", "chinh duong huyet"]);
    const explicitLogVerb = hasCmd(noAcc, ["ghi so", "luu so", "nhap so", "so tay", "ghi chi so", "ghi nhan", "lan do moi", "gia tri do", "luu duong huyet", "do duoc", "ghi ", "luu "]);
    const hasLogTimingOrUnit = hasCmd(noAcc, ["sau an", "luc doi", "truoc toi", "bua toi", "truoc ngu", "khi ngu", "ghi chu", "chu thich", "mmol", "milimol", "mili mol"]);
    const wordCount = noAcc.split(/\s+/).filter(Boolean).length;
    const ctxLogSave = careTab === "cpane-logbook" && mainTab === "tab-diabetes" && /\d/.test(noAcc)
      && !isDoctorQuestion && !isMultiVitalsText
      && (hasLogTimingOrUnit || wordCount <= 5)
      && !hasCmd(noAcc, ["doc", "mo", "tao", "xuat", "tai", "xem", "lich", "lich 24h", "lich 24", "don thuoc", "checklist", "thoi quen", "so sanh", "tra cuu", "them thuoc", "gia lap", "thuc don", "goi y", "kich ban"]);

    if (explicitLogVerb || ctxLogSave) {
      const numMatch = low.match(/(\d+(?:\.\d+)?)/);
      if (numMatch) {
        return { action: "logbook_save", text, noAcc, val: parseFloat(numMatch[1]), note: extractSpokenNote(text) };
      }
      if (hasCmd(noAcc, ["doc", "noi", "xem"])) return { action: "logbook_read", text };
      return { action: "logbook_tab", text };
    }

    // 10. Đơn thuốc & Lịch 24h (điền từng ô / thêm / xóa / nạp mẫu / xuất .ics)
    if (hasCmd(noAcc, ["bat nhac gio", "tat nhac gio", "bat chuong", "tat chuong"])) return { action: "notify_toggle", text };
    if (hasCmd(noAcc, ["thu chuong", "kiem tra chuong"])) return { action: "chime_test", text };
    if (hasCmd(noAcc, ["nap lai don thuoc", "don mau", "theo thuoc chinh"])) return { action: "rx_reset", text };
    if (hasCmd(noAcc, ["xuat lich 24h", "xuat lich uong thuoc", "xuat google calendar"]) && careTab !== "cpane-checkups" && careTab !== "cpane-plan") {
      return { action: "schedule_export", text };
    }
    const delRxMatch = noAcc.match(/xoa\s*thuoc\s*(.*)/i);
    if (delRxMatch) {
      return { action: "rx_delete", text, targetName: delRxMatch[1].trim() };
    }
    if (careTab === "cpane-schedule" && hasCmd(noAcc, ["them vao don thuoc", "luu don thuoc"])) {
      return { action: "rx_submit_current", text };
    }
    if (hasCmd(noAcc, ["ten thuoc", "lieu luong", "gio uong", "thoi diem uong"])) {
      return { action: "rx_field", text, noAcc, rx: parseRxFieldsFromSpeech(text, text.replace(/^(?:tên thuốc|liều lượng|giờ uống|thời điểm uống)\s*(?:là|:)?\s*/i, "")) };
    }
    const addMedMatch = low.match(/(?:thêm thuốc|kê thuốc|điền thuốc|nhập thuốc)\s+(.+)/i);
    if (addMedMatch) {
      return { action: "rx_add", text, rx: parseRxFieldsFromSpeech(text, addMedMatch[1].trim()) };
    }

    // 10B. Giả lập What-If (ưu tiên trước vitals_fill khi nói mục tiêu / đang ở tab Giả lập)
    const simTargeted = hasCmd(noAcc, ["gia lap", "muc tieu can nang", "muc tieu glucose", "muc tieu hba1c", "what if"])
      || (careTab === "cpane-simulate" && mainTab === "tab-diabetes" && (hasCmd(noAcc, ["chay mo hinh", "chay gia lap", "muc tieu"]) || /\d/.test(noAcc)));
    if (simTargeted) {
      if (hasCmd(noAcc, ["doc"]) && !/\d/.test(noAcc) && !hasCmd(noAcc, ["chay"])) return { action: "simulate_read", text };
      return { action: "simulate_run", text, noAcc };
    }

    // 11. Cột Chỉ số Sức khỏe bên trái (điền nhiều chỉ số cùng lúc)
    const vitals = parseVitalsFieldsFromSpeech(text, noAcc);
    const hasFillVerb = hasCmd(noAcc, ["dien", "nhap", "cap nhat", "chinh", "doi thuoc", "doi sang", "thay doi", "dat chi so", "bo sung", "them trieu chung", "xoa trieu chung", "du doan ngay", "danh gia ngay", "roi du doan", "roi danh gia"]);
    const shouldFillVitals = vitals.changedKeys.length > 0 && (
      hasFillVerb
      || vitals.changedKeys.length >= 2
      || vitals.changedKeys.some((k) => ["hba1c", "height", "age", "egfr", "bp", "med", "htn", "hd", "smoke", "active", "symptoms"].includes(k))
    ) && !(isDoctorQuestion && !hasFillVerb);

    if (shouldFillVitals) {
      const predictAfter = hasCmd(noAcc, ["du doan", "danh gia", "phan tich nguy co", "tu van"]);
      return { action: "vitals_fill", text, noAcc, vitals, predictAfter };
    }

    // 12. Món Việt, So sánh & Mâm cơm
    if (hasCmd(noAcc, ["mam com mau", "nap mam com", "mam mau"])) return { action: "meal_preset", text };
    if (hasCmd(noAcc, ["xoa mam", "don mam"])) return { action: "meal_clear", text };
    if (hasCmd(noAcc, ["doc mam com", "mam com bao nhieu", "kiem tra mam com"])) return { action: "meal_read", text };

    const mealDelM = low.match(/xóa\s+(?:món\s+)?(.+?)\s+khỏi mâm/i);
    if (mealDelM) return { action: "meal_remove", text, target: cleanFoodEntity(mealDelM[1]) };

    const monABMatch = low.match(/món\s*([ab])\s*(?:là|:)?\s*(.+)/i);
    if (monABMatch && !low.includes("so sánh")) {
      return { action: "food_set_cmp", text, slot: monABMatch[1].toUpperCase(), dish: cleanFoodEntity(monABMatch[2]) };
    }

    const cmpMatch = low.match(/(?:so sánh(?:\s*hai|\s*2)?(?:\s*món)?\s+)?(.+?)\s+(?:với|và|hay|vs)\s+(.+)/i);
    if (
      (low.includes("so sánh") && cmpMatch)
      || (careTab === "cpane-food" && mainTab === "tab-diabetes" && cmpMatch && !hasCmd(noAcc, ["them", "xoa"]))
    ) {
      const a = cleanFoodEntity(cmpMatch[1].replace(/^(?:so sánh|hai món|2 món|món a là|món a)\s*/i, ""));
      const b = cleanFoodEntity(cmpMatch[2].replace(/^(?:món b là|món b)\s*/i, ""));
      if (a && b && !/^(hai|2)\s*món/i.test(a)) {
        return { action: "food_compare", text, dishA: a, dishB: b };
      }
    }

    const mealAddMatch = low.match(/thêm\s+(.+?)(?:\s+vào mâm(?:\s*cơm)?|$)/i);
    if (mealAddMatch && (low.includes("vào mâm") || careTab === "cpane-food")) {
      const rawBody = mealAddMatch[1];
      let portion = "1";
      if (/nửa phần|1\/2 phần|0\.5 phần|nửa/i.test(rawBody)) portion = "0.5";
      else if (/1\.5 phần|1 phần rưỡi|một phần rưỡi/i.test(rawBody)) portion = "1.5";
      const cleaned = rawBody
        .replace(/\b(?:1\/2|0\.5|1\.5|nửa|một rưỡi|1)?\s*(?:phần rưỡi|phần)\b/gi, "")
        .trim();
      const items = cleaned.split(/\s*(?:,|và)\s*/i).map(cleanFoodEntity).filter(Boolean);
      if (items.length) return { action: "meal_add", text, items, portion };
    }

    const lookupMatch = low.match(/(?:tra cứu món|tra cứu|tìm món|kiểm tra món|điền món)\s+(.+)/i);
    if (lookupMatch) {
      const dish = cleanFoodEntity(lookupMatch[1]);
      if (dish && !/^(?:món|nào|ăn|món ăn|món việt|hai món|2 món)$/i.test(dish)) {
        return { action: "food_lookup", text, dish };
      }
    }
    if (hasCmd(noAcc, ["so sanh", "mon viet", "tra cuu mon", "mam com"])) {
      return { action: "food_tab", text };
    }

    if (hasCmd(noAcc, ["lich 24h", "lich 24 gio", "lich 24", "lich uong thuoc", "don thuoc", "lich nhac nho"])
      || (hasCmd(noAcc, ["mo lich", "doc lich", "xem lich"]) && !hasCmd(noAcc, ["tai kham", "kham"]))) {
      if (hasCmd(noAcc, ["doc", "noi"])) return { action: "schedule_read", text };
      return { action: "schedule_tab", text };
    }

    // 14. Thực đơn 7 ngày & Đi chợ
    if (hasCmd(noAcc, ["xuat lich muc tieu", "xuat google calendar muc tieu"])) {
      return { action: "plan_export_ics", text };
    }
    if (hasCmd(noAcc, ["doc danh sach di cho", "doc gio do", "can mua gi"])) {
      return { action: "grocery_read", text };
    }
    if (hasCmd(noAcc, ["cap nhat gio do", "lam moi gio do"])) {
      return { action: "grocery_refresh", text };
    }
    if (hasCmd(noAcc, ["tai phieu cham soc", "tai lich lo trinh"])) {
      return { action: "plan_download_sheet", text };
    }
    const dayAskM = noAcc.match(/(?:thu\s*([2-7]|hai|ba|tu|bon|nam|sau|bay)|chu\s*nhat)/i);
    if (dayAskM && hasCmd(noAcc, ["thuc don", "an gi", "doc"]) && !hasCmd(noAcc, ["tao", "doi", "moi", "cao"])) {
      return { action: "menu_day_read", text, noAcc };
    }
    if (hasCmd(noAcc, ["thuc don", "di cho", "hom nay an gi"]) && !hasCmd(noAcc, ["met", "chong mat", "buon non", "run tay", "khat", "tieu nhieu"])) {
      if (hasCmd(noAcc, ["tao", "doi", "moi", "cao"])) return { action: "menu_generate", text, noAcc };
      if (hasCmd(noAcc, ["doc", "noi"])) return { action: "menu_read", text, noAcc };
      return { action: "menu_tab", text, noAcc };
    }

    // 15. Đánh giá toàn diện hoặc Bác sĩ AI Chat
    if (hasCmd(noAcc, ["danh gia toan dien", "du doan nguy co", "kiem tra suc khoe"])) {
      return { action: "eval_all", text };
    }
    return { action: "chat_fallback", text };
  }

  async function executeVoiceIntent(rawTranscript) {
    const intent = classifyVoiceAction(rawTranscript, pendingVoiceSlot);
    const { action, text } = intent;
    const noAcc = intent.noAcc || stripViAccents(text);
    pendingVoiceSlot = null;

    if (action === "stop") {
      stopAllVoiceIO(true);
      setVoiceStatus("🔇 Đã tắt chế độ rảnh tay và dừng đọc.");
      return;
    }

    if (action === "profile") {
      const mapProf = { "ban than": ["self", "Bản thân"], "bo": ["dad", "Bố"], "me": ["mom", "Mẹ"] };
      const [key, label] = mapProf[intent.target] || ["self", "Bản thân"];
      if (profileSelect) {
        profileSelect.value = key;
        profileSelect.dispatchEvent(new Event("change"));
      }
      const msg = `Đã chuyển sang hồ sơ ${label}.`;
      setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ⚡ ${escapeHtml(msg)}`);
      speakVoiceReply(msg, handsFreeMode);
      return;
    }

    if (action === "chat_clear") {
      switchTab("diabetes");
      document.getElementById("btn-clear-chat")?.click();
      const msg = "Đã làm mới cuộc trò chuyện phòng khám.";
      setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ⚡ ${msg}`);
      speakVoiceReply(msg, handsFreeMode);
      return;
    }
    if (action === "preset_renal" || action === "preset_hypo") {
      switchTab("diabetes");
      const sel = action === "preset_renal" ? '.qbtn[data-preset="renal"]' : '.qbtn[data-preset="hypo"]';
      const btn = document.querySelector(sel);
      if (btn) {
        if (action === "preset_renal") {
          inpEgfr.value = 25;
          document.getElementById("inp-med").value = "Metformin";
          inpGlucose.value = 185;
          chkMissingA1c.checked = false;
          inpA1c.disabled = false;
          inpA1c.value = 8.1;
          updateVitalsUI();
        } else {
          inpGlucose.value = 55;
          updateVitalsUI();
        }
        setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ⚡ Đang chạy kịch bản tư vấn...`);
        const res = await sendQuery(btn.dataset.q);
        if (res && res.doctor_response) {
          speakVoiceReply(res.doctor_response, handsFreeMode, true);
        }
      }
      return;
    }
    if (action === "kpi_read") {
      switchTab("diabetes");
      let prob = document.getElementById("sum-prob")?.textContent || "--%";
      if (prob === "--%") {
        const res = await sendQuery("Bác sĩ đánh giá giúp tôi toàn diện tình trạng đường huyết và nguy cơ mắc bệnh đái tháo đường dựa trên các chỉ số hiện tại.");
        if (res && res.doctor_response) {
          speakVoiceReply(res.doctor_response, handsFreeMode, true);
          return;
        }
      }
      const tier = document.getElementById("sum-tier")?.textContent || "";
      const comp = document.getElementById("sum-comp")?.textContent || "";
      const msg = `Nguy cơ tiểu đường hiện là ${prob}, phân tầng ${tier}, điểm biến chứng ${comp}.`;
      setVoiceStatus(`🎙️ "${escapeHtml(text)}" → 🔊 ${escapeHtml(msg)}`);
      speakVoiceReply(msg, handsFreeMode);
      return;
    }

    if (action === "egfr_calc") {
      switchTab("diabetes");
      document.getElementById("inp-creat").value = intent.creat;
      document.getElementById("inp-creat-unit").value = intent.unit || "µmol/L";
      if (intent.sex) document.getElementById("inp-sex").value = intent.sex;
      setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ⚡ Đang tính eGFR từ Creatinine ${intent.creat}...`);
      const egfrVal = await runCalcEgfr();
      const msg = egfrVal != null
        ? `Đã điền Creatinine ${intent.creat} và tính được độ lọc cầu thận eGFR là ${egfrVal}.`
        : "Không tính được eGFR từ giá trị vừa nhập.";
      setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ⚡ ${escapeHtml(msg)}`);
      speakVoiceReply(msg, handsFreeMode);
      return;
    }

    if (action === "vitals_fill") {
      switchTab("diabetes");
      const v = intent.vitals;
      const summaryParts = [];
      if (v.glucose !== undefined) {
        inpGlucose.value = v.glucose;
        if (v.glucoseIsMmol && inpMmol) inpMmol.value = v.glucoseRaw;
        summaryParts.push(`đường huyết ${v.glucose} mờ gờ`);
      }
      if (v.missingHba1c === true) {
        chkMissingA1c.checked = true;
        inpA1c.disabled = true;
        summaryParts.push("chưa có HbA1c");
      } else if (v.hba1c !== undefined) {
        chkMissingA1c.checked = false;
        inpA1c.disabled = false;
        inpA1c.value = v.hba1c;
        summaryParts.push(`HbA1c ${v.hba1c}%`);
      }
      if (v.weight !== undefined) {
        inpWeight.value = v.weight;
        summaryParts.push(`nặng ${v.weight} kg`);
      }
      if (v.height !== undefined) {
        inpHeight.value = v.height;
        summaryParts.push(`cao ${v.height} cm`);
      }
      if (v.age !== undefined) {
        inpAge.value = v.age;
        summaryParts.push(`${v.age} tuổi`);
      }
      if (v.egfr !== undefined) {
        inpEgfr.value = v.egfr;
        summaryParts.push(`eGFR ${v.egfr}`);
      }
      if (v.bp !== undefined) {
        inpBp.value = v.bp;
        summaryParts.push(`huyết áp ${v.bp}`);
      }
      if (v.med !== undefined) {
        document.getElementById("inp-med").value = v.med;
        summaryParts.push(`thuốc ${v.med || "chưa dùng"}`);
      }
      if (v.htn !== undefined) {
        document.getElementById("chk-htn").checked = v.htn;
        summaryParts.push(v.htn ? "có tăng huyết áp" : "không tăng huyết áp");
      }
      if (v.hd !== undefined) {
        document.getElementById("chk-hd").checked = v.hd;
        summaryParts.push(v.hd ? "có bệnh tim" : "không bệnh tim");
      }
      if (v.smoke !== undefined) {
        document.getElementById("chk-smoke").checked = v.smoke;
        summaryParts.push(v.smoke ? "có hút thuốc" : "không hút thuốc");
      }
      if (v.active !== undefined) {
        document.getElementById("chk-active").checked = v.active;
        summaryParts.push(v.active ? "vận động đều" : "ít vận động");
      }
      if (v.clearSymptoms) {
        document.querySelectorAll("#symptoms-box input").forEach((c) => { c.checked = false; });
        summaryParts.push("đã xóa hết triệu chứng");
      } else {
        document.querySelectorAll("#symptoms-box input").forEach((c) => {
          if (Object.prototype.hasOwnProperty.call(v.symptomsToSet, c.value)) {
            c.checked = v.symptomsToSet[c.value];
            summaryParts.push(`${v.symptomsToSet[c.value] ? "có" : "bỏ"} ${c.value.toLowerCase()}`);
          }
        });
      }
      updateVitalsUI();
      saveCurrentProfileState();

      if (intent.predictAfter) {
        setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ⚡ Đã điền chỉ số & đang dự đoán nguy cơ...`);
        const res = await sendQuery("Bác sĩ đánh giá giúp tôi toàn diện tình trạng đường huyết và nguy cơ mắc bệnh đái tháo đường dựa trên các chỉ số hiện tại.");
        if (res && res.doctor_response) {
          speakVoiceReply(`Đã cập nhật ${summaryParts.join(", ")}. ${res.doctor_response}`, handsFreeMode, true);
        }
      } else {
        const bmiTxt = document.getElementById("bmi-badge")?.textContent || "";
        const msg = `Đã điền ${summaryParts.join(", ")}. ${bmiTxt}.`;
        setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ⚡ ${escapeHtml(msg)}`);
        speakVoiceReply(msg, handsFreeMode);
      }
      return;
    }

    if (action === "housing_read") {
      switchTab("housing");
      const price = document.getElementById("h-res-price")?.textContent || "--";
      const unit = document.getElementById("h-res-unit")?.textContent || "";
      const seg = document.getElementById("h-res-segment")?.textContent || "";
      const rng = document.getElementById("h-res-range")?.textContent || "";
      const hl = Array.from(document.querySelectorAll("#h-res-highlights li")).slice(0, 3).map((li) => li.textContent.trim()).join(". ");
      const msg = `Giá nhà dự kiến ${price}, đơn giá ${unit}, phân khúc ${seg}, khoảng giá ${rng}. ${hl}`;
      setVoiceStatus(`🎙️ "${escapeHtml(text)}" → 🔊 Đang đọc báo cáo định giá nhà...`);
      speakVoiceReply(msg, handsFreeMode, true);
      return;
    }

    if (action === "housing_fill_predict") {
      switchTab("housing");
      const f = intent.fields;
      if (f.preset === "townhouse") document.querySelectorAll(".housing-preset")[0]?.click();
      else if (f.preset === "alley") document.querySelectorAll(".housing-preset")[1]?.click();
      else if (f.preset === "villa") document.querySelectorAll(".housing-preset")[2]?.click();

      if (f.area !== undefined) document.getElementById("h-area").value = f.area;
      if (f.frontage !== undefined) document.getElementById("h-frontage").value = f.frontage;
      if (f.road !== undefined) document.getElementById("h-road").value = f.road;
      if (f.floors !== undefined) document.getElementById("h-floors").value = f.floors;
      if (f.bed !== undefined) document.getElementById("h-bed").value = f.bed;
      if (f.bath !== undefined) document.getElementById("h-bath").value = f.bath;
      if (f.dir) document.getElementById("h-dir").value = f.dir;
      if (f.balcony) document.getElementById("h-balcony").value = f.balcony;
      if (f.legal) document.getElementById("h-legal").value = f.legal;
      if (f.furn) document.getElementById("h-furn").value = f.furn;

      setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ⚡ Đã điền thông số nhà & đang định giá...`);
      await runHousingPredict();
      const price = document.getElementById("h-res-price")?.textContent || "";
      const unit = document.getElementById("h-res-unit")?.textContent || "";
      speakVoiceReply(`Đã điền thông số căn nhà và định giá dự kiến khoảng ${price}, đơn giá ${unit}.`, handsFreeMode);
      return;
    }

    if (action === "housing_predict") {
      switchTab("housing");
      setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ⚡ Đang định giá bất động sản...`);
      await runHousingPredict();
      const price = document.getElementById("h-res-price")?.textContent || "";
      const unit = document.getElementById("h-res-unit")?.textContent || "";
      speakVoiceReply(`Giá dự kiến khoảng ${price}, đơn giá ${unit}.`, handsFreeMode);
      return;
    }
    if (action === "housing_tab") {
      switchTab("housing");
      const msg = "Đã mở hệ thống Định giá Nhà Việt Nam. Bạn hãy đọc diện tích, số tầng, hướng nhà để mình tự điền và định giá.";
      setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ⚡ ${msg}`);
      speakVoiceReply(msg, handsFreeMode);
      return;
    }
    if (action === "market_clear") {
      switchTab("market");
      document.getElementById("btn-market-clear")?.click();
      const msg = "Đã làm mới cuộc trò chuyện phân tích thị trường.";
      setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ⚡ ${msg}`);
      speakVoiceReply(msg, handsFreeMode);
      return;
    }
    if (action === "market_read_quotes") {
      switchTab("market");
      const stocks = Array.from(document.querySelectorAll("#market-stock-list .market-card, #market-stock-list .mkt-card")).map((c) => c.textContent.replace(/\s+/g, " ").trim()).slice(0, 4).join(". ");
      const golds = Array.from(document.querySelectorAll("#market-gold-list .market-card, #market-gold-list .mkt-card")).map((c) => c.textContent.replace(/\s+/g, " ").trim()).slice(0, 3).join(". ");
      const msg = (stocks || golds)
        ? `Bảng giá thị trường hiện tại: ${stocks}. Thị trường vàng: ${golds}.`
        : "Đang tải bảng giá chứng khoán và vàng.";
      setVoiceStatus(`🎙️ "${escapeHtml(text)}" → 🔊 Đang đọc bảng giá thị trường...`);
      speakVoiceReply(msg, handsFreeMode, true);
      return;
    }
    if (action === "market_ask" || action === "market_free_ask") {
      switchTab("market");
      const isSym = action === "market_ask";
      const targetVi = isSym ? (intent.symbol === "VANG" ? "Vàng" : intent.symbol) : text;
      const cat = /vang|sjc|xau/i.test(noAcc) ? "gold" : (/fpt|hpg|vcb|co phieu|vn30/i.test(noAcc) ? "stock" : "all");
      const queryToAsk = isSym ? `Phân tích xu hướng ${targetVi}` : text;
      setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ⚡ Đang hỏi Trợ lý Thị trường...`);
      const ans = await sendMarketQuery(queryToAsk, cat);
      speakVoiceReply(ans || `Đã cập nhật phân tích thị trường cho ${targetVi}.`, handsFreeMode, true);
      return;
    }
    if (action === "market_tab") {
      switchTab("market");
      const msg = "Đã mở bảng Thị trường Chứng khoán và Vàng.";
      setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ⚡ ${msg}`);
      speakVoiceReply(msg, handsFreeMode);
      return;
    }
    if (action === "telco_read") {
      switchTab("telco");
      const prob = document.getElementById("t-res-prob")?.textContent || "--%";
      const tier = document.getElementById("t-res-tier")?.textContent || "";
      const act = document.getElementById("t-res-action")?.textContent || "";
      const factors = Array.from(document.querySelectorAll("#t-res-factors li")).slice(0, 3).map((li) => li.textContent.trim()).join(". ");
      const msg = `Nguy cơ rời mạng là ${prob}, phân tầng ${tier}. Khuyến nghị: ${act}. ${factors}`;
      setVoiceStatus(`🎙️ "${escapeHtml(text)}" → 🔊 Đang đọc kết quả Rủi ro Khách hàng...`);
      speakVoiceReply(msg, handsFreeMode, true);
      return;
    }
    if (action === "telco_fill_predict") {
      switchTab("telco");
      const f = intent.fields;
      if (f.preset === "risk") document.querySelectorAll(".telco-preset")[0]?.click();
      else if (f.preset === "loyal") document.querySelectorAll(".telco-preset")[1]?.click();

      if (f.tenure !== undefined) document.getElementById("t-tenure").value = f.tenure;
      if (f.charge !== undefined) document.getElementById("t-charge").value = f.charge;
      if (f.contract) document.getElementById("t-contract").value = f.contract;
      if (f.internet) document.getElementById("t-internet").value = f.internet;
      if (f.pay) document.getElementById("t-pay").value = f.pay;
      if (f.sec) document.getElementById("t-sec").value = f.sec;
      if (f.tech) document.getElementById("t-tech").value = f.tech;

      setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ⚡ Đã điền hồ sơ thuê bao & đang đánh giá...`);
      await runTelcoPredict();
      const prob = document.getElementById("t-res-prob")?.textContent || "";
      const tier = document.getElementById("t-res-tier")?.textContent || "";
      speakVoiceReply(`Đã điền thông số thuê bao. Nguy cơ rời mạng là ${prob}, phân tầng ${tier}.`, handsFreeMode);
      return;
    }
    if (action === "telco_predict") {
      switchTab("telco");
      setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ⚡ Đang đánh giá rủi ro rời mạng...`);
      await runTelcoPredict();
      const prob = document.getElementById("t-res-prob")?.textContent || "";
      const tier = document.getElementById("t-res-tier")?.textContent || "";
      speakVoiceReply(`Nguy cơ rời mạng là ${prob}, phân tầng ${tier}.`, handsFreeMode);
      return;
    }
    if (action === "telco_tab") {
      switchTab("telco");
      const msg = "Đã mở hệ thống Dự đoán Rủi ro Khách hàng. Bạn hãy đọc thâm niên, giá cước và loại hợp đồng.";
      setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ⚡ ${msg}`);
      speakVoiceReply(msg, handsFreeMode);
      return;
    }
    if (action === "diabetes_tab") {
      switchTab("diabetes");
      const msg = "Đã quay về trang Dự đoán Tiểu đường.";
      setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ⚡ ${msg}`);
      speakVoiceReply(msg, handsFreeMode);
      return;
    }

    if (action === "logbook_reset") {
      openCareSubTab("logbook");
      document.getElementById("btn-reset-log")?.click();
      const msg = "Đã đặt lại dữ liệu mẫu cho Sổ tay Đường huyết.";
      setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ⚡ ${msg}`);
      speakVoiceReply(msg, handsFreeMode);
      return;
    }
    if (action === "logbook_delete_last") {
      openCareSubTab("logbook");
      const delBtn = document.querySelector("#log-table-box .log-del");
      if (delBtn) {
        delBtn.click();
        const msg = "Đã xóa lần đo gần nhất khỏi sổ tay đường huyết.";
        setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ⚡ ${msg}`);
        speakVoiceReply(msg, handsFreeMode);
      } else {
        const msg = "Sổ tay hiện không còn dòng nào để xóa.";
        setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ${msg}`);
        speakVoiceReply(msg, handsFreeMode);
      }
      return;
    }
    if (action === "logbook_submit_current") {
      openCareSubTab("logbook");
      const curVal = document.getElementById("log-val")?.value;
      const curUnit = document.getElementById("log-unit")?.value || "mg/dL";
      const curCtx = document.getElementById("log-ctx")?.value || "";
      document.getElementById("btn-add-log")?.click();
      const msg = `Đã lưu ${curVal} ${curUnit === "mmol/L" ? "mili mol" : "mờ gờ"} ${curCtx.toLowerCase()} vào sổ tay.`;
      setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ⚡ ${escapeHtml(msg)}`);
      speakVoiceReply(msg, handsFreeMode);
      return;
    }
    if (action === "logbook_field") {
      openCareSubTab("logbook");
      const f = intent.field || {};
      const parts = [];
      if (f.val !== undefined) {
        document.getElementById("log-val").value = f.val;
        parts.push(`giá trị ${f.val}`);
      }
      if (f.unit) {
        document.getElementById("log-unit").value = f.unit;
        parts.push(`đơn vị ${f.unit}`);
      }
      if (f.ctx) {
        document.getElementById("log-ctx").value = f.ctx;
        parts.push(`thời điểm ${f.ctx}`);
      }
      if (f.note !== undefined) {
        document.getElementById("log-note").value = f.note;
        parts.push(`ghi chú ${f.note}`);
      }
      const msg = `Đã điền ${parts.join(", ")}. Bạn có thể đọc thêm ô khác hoặc nói 'Lưu vào sổ tay'.`;
      setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ✏️ ${escapeHtml(msg)}`);
      speakVoiceReply(msg, handsFreeMode);
      return;
    }
    if (action === "logbook_save") {
      openCareSubTab("logbook");
      const val = intent.val;
      const isMmol = (/mmol|milimol|mili mol/i.test(noAcc) || val < 35) && !/mg/i.test(noAcc);
      document.getElementById("log-unit").value = isMmol ? "mmol/L" : "mg/dL";
      document.getElementById("log-val").value = val;
      let ctxLabel = "Lúc đói sáng";
      if (/sau an/i.test(noAcc)) ctxLabel = "Sau ăn 2 giờ";
      else if (/bua toi|truoc toi/i.test(noAcc)) ctxLabel = "Trước bữa tối";
      else if (/ngu|dem/i.test(noAcc)) ctxLabel = "Trước khi ngủ";
      document.getElementById("log-ctx").value = ctxLabel;
      const noteText = intent.note || "Ghi bằng giọng nói";
      document.getElementById("log-note").value = noteText;
      document.getElementById("btn-add-log")?.click();
      const msg = `Đã điền và lưu ${val} ${isMmol ? "mili mol" : "mờ gờ"} lúc ${ctxLabel.toLowerCase()} vào sổ tay${intent.note ? `, ghi chú ${intent.note}` : ""}.`;
      setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ⚡ ${escapeHtml(msg)}`);
      speakVoiceReply(msg, handsFreeMode);
      return;
    }
    if (action === "logbook_read") {
      openCareSubTab("logbook");
      const kpis = Array.from(document.querySelectorAll("#log-stats .log-kpi")).map((el) => el.textContent.trim()).join(", ");
      const msg = kpis ? `Thống kê sổ tay đường huyết của bạn: ${kpis}.` : "Sổ tay hiện chưa có lần đo nào.";
      setVoiceStatus(`🎙️ "${escapeHtml(text)}" → 🔊 Đang đọc Sổ tay...`);
      speakVoiceReply(msg, handsFreeMode, true);
      return;
    }
    if (action === "logbook_tab") {
      openCareSubTab("logbook");
      pendingVoiceSlot = "logbook";
      const msg = "Đã mở Sổ tay Đường huyết. Bạn vừa đo bao nhiêu và lúc nào?";
      setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ⚡ ${msg}`);
      speakVoiceReply(msg, handsFreeMode);
      return;
    }

    if (action === "food_set_cmp") {
      openCareSubTab("food");
      const targetId = intent.slot === "B" ? "food-cmp-b" : "food-cmp-a";
      document.getElementById(targetId).value = intent.dish;
      const aVal = (document.getElementById("food-cmp-a")?.value || "").trim();
      const bVal = (document.getElementById("food-cmp-b")?.value || "").trim();
      if (aVal && bVal && intent.slot === "B") {
        setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ⚡ Đã điền món B và đang so sánh ${escapeHtml(aVal)} vs ${escapeHtml(bVal)}...`);
        await runFoodCompare();
        const summary = document.getElementById("food-cmp-summary")?.textContent || `Đã so sánh xong ${aVal} và ${bVal}.`;
        speakVoiceReply(summary, handsFreeMode, true);
      } else {
        const msg = `Đã điền món ${intent.slot} là ${intent.dish}.`;
        setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ✏️ ${escapeHtml(msg)}`);
        speakVoiceReply(msg, handsFreeMode);
      }
      return;
    }
    if (action === "meal_read") {
      openCareSubTab("food");
      const sumTxt = document.getElementById("meal-plate-summary")?.textContent?.replace(/\s+/g, " ").trim() || "";
      const itemsTxt = (mealPlateItems || []).map((it) => `${it.name} ${it.portion} phần`).join(", ");
      const msg = itemsTxt ? `Mâm cơm hiện có: ${itemsTxt}. ${sumTxt}` : "Mâm cơm hiện đang trống.";
      setVoiceStatus(`🎙️ "${escapeHtml(text)}" → 🔊 Đang đọc mâm cơm...`);
      speakVoiceReply(msg, handsFreeMode, true);
      return;
    }
    if (action === "meal_remove") {
      openCareSubTab("food");
      const tNoAcc = stripViAccents(intent.target || "");
      const idx = (mealPlateItems || []).findIndex((it) => stripViAccents(it.name).includes(tNoAcc));
      if (idx >= 0) {
        const removed = mealPlateItems.splice(idx, 1)[0];
        renderMealPlate();
        const msg = `Đã xóa món ${removed.name} khỏi mâm cơm.`;
        setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ⚡ ${escapeHtml(msg)}`);
        speakVoiceReply(msg, handsFreeMode);
      } else {
        const msg = `Không tìm thấy món ${intent.target} trong mâm cơm.`;
        setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ${escapeHtml(msg)}`);
        speakVoiceReply(msg, handsFreeMode);
      }
      return;
    }
    if (action === "cal_mark_done") {
      openCareSubTab("schedule");
      await refreshSchedule();
      const btns = Array.from(document.querySelectorAll("#sched-grid .cal-done-btn"));
      const targetNoAcc = noAcc.replace(/hoan thanh cu|danh dau xong|xong cu|thuoc/gi, " ").trim();
      let matchedBtn = btns.find((b) => {
        const rowTxt = stripViAccents(b.closest(".cal-event")?.textContent || "");
        return targetNoAcc && targetNoAcc.split(/\s+/).some((tok) => tok.length >= 2 && rowTxt.includes(tok));
      });
      if (!matchedBtn) {
        matchedBtn = btns.find((b) => !b.classList.contains("voted")) || btns[0];
      }
      if (matchedBtn) {
        matchedBtn.click();
        const actTitle = matchedBtn.closest(".cal-event")?.querySelector(".cal-event-body strong")?.textContent || "lịch";
        const msg = `Đã cập nhật trạng thái hoàn thành cho ${actTitle}.`;
        setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ✅ ${escapeHtml(msg)}`);
        speakVoiceReply(msg, handsFreeMode);
      } else {
        speakVoiceReply("Chưa có mục nào trong lịch 24 giờ.", handsFreeMode);
      }
      return;
    }
    if (action === "rx_delete") {
      openCareSubTab("schedule");
      const meds = getActiveCustomMeds();
      const tNoAcc = stripViAccents(intent.targetName || "");
      let delIdx = meds.length - 1;
      if (tNoAcc && !/^(cuoi|nay|vua roi)$/.test(tNoAcc)) {
        const found = meds.findIndex((m) => stripViAccents(m.name).includes(tNoAcc));
        if (found >= 0) delIdx = found;
      }
      if (delIdx >= 0 && meds[delIdx]) {
        const removed = meds.splice(delIdx, 1)[0];
        saveCurrentProfileState();
        renderPrescribedMeds();
        refreshSchedule();
        const msg = `Đã xóa thuốc ${removed.name} khỏi đơn.`;
        setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ⚡ ${escapeHtml(msg)}`);
        speakVoiceReply(msg, handsFreeMode);
      } else {
        speakVoiceReply("Đơn thuốc hiện đang trống.", handsFreeMode);
      }
      return;
    }
    if (action === "rx_submit_current") {
      openCareSubTab("schedule");
      const curName = (document.getElementById("rx-name")?.value || "").trim();
      if (curName) {
        document.getElementById("btn-add-rx")?.click();
        const msg = `Đã thêm thuốc ${curName} vào đơn thuốc và cập nhật lịch 24 giờ.`;
        setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ⚡ ${escapeHtml(msg)}`);
        speakVoiceReply(msg, handsFreeMode);
      } else {
        speakVoiceReply("Ô tên thuốc đang trống, bạn hãy đọc tên thuốc cần thêm.", handsFreeMode);
      }
      return;
    }
    if (action === "rx_field") {
      openCareSubTab("schedule");
      const r = intent.rx || {};
      const parts = [];
      if (/ten thuoc/i.test(noAcc) && r.name) {
        document.getElementById("rx-name").value = r.name;
        parts.push(`tên thuốc ${r.name}`);
      }
      if (/lieu luong/i.test(noAcc) && r.dose) {
        document.getElementById("rx-dose").value = r.dose;
        parts.push(`liều ${r.dose}`);
      }
      if (/gio uong/i.test(noAcc) && r.foundTime) {
        document.getElementById("rx-time").value = r.time;
        parts.push(`giờ ${r.time}`);
      }
      if (/thoi diem/i.test(noAcc) && r.relation) {
        document.getElementById("rx-relation").value = r.relation;
        parts.push(r.relation);
      }
      const msg = parts.length
        ? `Đã điền ${parts.join(", ")}. Bạn có thể nói 'Thêm vào đơn thuốc' khi xong.`
        : "Đã mở form Đơn thuốc bác sĩ.";
      setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ✏️ ${escapeHtml(msg)}`);
      speakVoiceReply(msg, handsFreeMode);
      return;
    }

    if (action === "food_compare") {
      openCareSubTab("food");
      document.getElementById("food-cmp-a").value = intent.dishA;
      document.getElementById("food-cmp-b").value = intent.dishB;
      setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ⚡ Agent đang so sánh ${escapeHtml(intent.dishA)} và ${escapeHtml(intent.dishB)}...`);
      await runFoodCompare();
      const summary = document.getElementById("food-cmp-summary")?.textContent || `Đã so sánh xong ${intent.dishA} và ${intent.dishB}.`;
      speakVoiceReply(summary, handsFreeMode, true);
      return;
    }
    if (action === "food_tab") {
      openCareSubTab("food");
      pendingVoiceSlot = "compare";
      const msg = "Đã mở mục Món Việt và So sánh. Bạn muốn so sánh món nào với món nào?";
      setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ⚡ ${msg}`);
      speakVoiceReply(msg, handsFreeMode);
      return;
    }
    if (action === "food_lookup") {
      openCareSubTab("food");
      document.getElementById("food-single-input").value = intent.dish;
      setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ⚡ Agent đang tra cứu ${escapeHtml(intent.dish)}...`);
      await runFoodLookup();
      const titleTxt = document.querySelector("#food-single-card .food-title")?.textContent || intent.dish;
      const metricsTxt = document.querySelector("#food-single-card .food-light-line")?.textContent || "";
      speakVoiceReply(`Món ${titleTxt}. ${metricsTxt}`, handsFreeMode);
      return;
    }
    if (action === "meal_preset") {
      openCareSubTab("food");
      document.querySelector(".meal-preset")?.click();
      const summary = document.getElementById("meal-plate-summary")?.textContent || "Đã nạp mâm cơm mẫu.";
      setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ⚡ Đã nạp mâm cơm mẫu.`);
      speakVoiceReply(summary, handsFreeMode);
      return;
    }
    if (action === "meal_clear") {
      openCareSubTab("food");
      document.getElementById("btn-meal-clear")?.click();
      const msg = "Đã xóa sạch mâm cơm.";
      setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ⚡ ${msg}`);
      speakVoiceReply(msg, handsFreeMode);
      return;
    }
    if (action === "meal_add") {
      openCareSubTab("food");
      const items = intent.items || (intent.item ? [intent.item] : []);
      const portionEl = document.getElementById("meal-item-portion");
      if (portionEl && intent.portion) portionEl.value = intent.portion;
      for (const item of items) {
        document.getElementById("meal-item-name").value = item;
        document.getElementById("btn-meal-add")?.click();
      }
      const summary = document.getElementById("meal-plate-summary")?.textContent || "";
      const msg = `Đã thêm ${items.join(", ")} vào mâm cơm. ${summary}`;
      setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ⚡ ${escapeHtml(`Đã thêm ${items.join(", ")} vào mâm cơm.`)}`);
      speakVoiceReply(msg, handsFreeMode);
      return;
    }

    if (action === "notify_toggle") {
      openCareSubTab("schedule");
      document.getElementById("btn-toggle-notify")?.click();
      const msg = remindersEnabled ? "Đã bật nhắc giờ uống thuốc trên máy." : "Đã tắt nhắc giờ tự động.";
      setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ⚡ ${msg}`);
      speakVoiceReply(msg, handsFreeMode);
      return;
    }
    if (action === "chime_test") {
      openCareSubTab("schedule");
      document.getElementById("btn-test-chime")?.click();
      return;
    }
    if (action === "rx_reset") {
      openCareSubTab("schedule");
      document.getElementById("btn-reset-meds")?.click();
      const msg = "Đã nạp lại đơn thuốc mẫu theo thuốc chính.";
      setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ⚡ ${msg}`);
      speakVoiceReply(msg, handsFreeMode);
      return;
    }
    if (action === "schedule_export") {
      openCareSubTab("schedule");
      document.getElementById("btn-export-ics")?.click();
      const msg = "Đang xuất file lịch uống thuốc sang Google Calendar.";
      setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ⚡ ${msg}`);
      speakVoiceReply(msg, handsFreeMode);
      return;
    }
    if (action === "rx_add") {
      openCareSubTab("schedule");
      const rx = intent.rx || parseRxFieldsFromSpeech(text, intent.rawMed);
      if (rx.name) {
        document.getElementById("rx-name").value = rx.name;
        if (document.getElementById("rx-dose")) document.getElementById("rx-dose").value = rx.dose || "1 viên";
        document.getElementById("rx-time").value = rx.time || "07:15";
        if (document.getElementById("rx-relation")) document.getElementById("rx-relation").value = rx.relation || "Trong hoặc ngay sau ăn";
        if (document.getElementById("rx-note")) document.getElementById("rx-note").value = rx.note || "";
        document.getElementById("btn-add-rx")?.click();
        const msg = `Đã thêm thuốc ${rx.name}, liều ${rx.dose}, uống lúc ${rx.time}, ${rx.relation.toLowerCase()}.`;
        setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ⚡ ${escapeHtml(msg)}`);
        speakVoiceReply(msg, handsFreeMode);
        return;
      }
    }
    if (action === "schedule_read") {
      openCareSubTab("schedule");
      await refreshSchedule();
      const lines = (lastScheduleRows || []).map((r) => `${r["Khung giờ"]}: ${r["Hoạt động"]}`).join(". ");
      const msg = lines ? `Lịch 24 giờ hôm nay: ${lines}` : "Đã mở Lịch 24 giờ.";
      setVoiceStatus(`🎙️ "${escapeHtml(text)}" → 🔊 Đang đọc Lịch 24 giờ...`);
      speakVoiceReply(msg, handsFreeMode, true);
      return;
    }
    if (action === "schedule_tab") {
      openCareSubTab("schedule");
      const msg = "Đã mở Đơn thuốc bác sĩ và Lịch 24 giờ.";
      setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ⚡ ${msg}`);
      speakVoiceReply(msg, handsFreeMode);
      return;
    }

    if (action === "simulate_read") {
      openCareSubTab("simulate");
      const msg = lastSimResult?.roadmap
        ? `Mục tiêu đạt trong ${lastSimResult.roadmap.weeks_needed} tuần với khẩu phần ${lastSimResult.roadmap.target_kcal} kilo calo mỗi ngày.`
        : "Đã mở Giả lập What-If, bạn hãy bấm chạy mô hình để xem lộ trình.";
      setVoiceStatus(`🎙️ "${escapeHtml(text)}" → 🔊 ${escapeHtml(msg)}`);
      speakVoiceReply(msg, handsFreeMode, true);
      return;
    }
    if (action === "simulate_run") {
      openCareSubTab("simulate");
      const wMatch = noAcc.match(/(?:can nang|nang|xuong|ve)\s*(\d+(?:\.\d+)?)\s*(?:kg|ky|can)?/i);
      const gMatch = noAcc.match(/(?:duong|glucose)\s*(?:ve|xuong|con|muc)?\s*(\d+(?:\.\d+)?)/i);
      const a1cMatch = noAcc.match(/(?:hba1c|a1c)\s*(?:ve|xuong|con|muc)?\s*(\d+(?:\.\d+)?)/i);
      if (wMatch) {
        simWeight.value = wMatch[1];
        document.getElementById("val-sim-weight").textContent = `${wMatch[1]} kg`;
      }
      if (gMatch) {
        simGlucose.value = gMatch[1];
        document.getElementById("val-sim-glucose").textContent = `${gMatch[1]} mg/dL`;
      }
      if (a1cMatch && document.getElementById("sim-hba1c")) {
        document.getElementById("sim-hba1c").value = a1cMatch[1];
      }
      setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ⚡ Đang chạy giả lập mục tiêu AI...`);
      const simRes = await runSimulation();
      const simMsg = simRes?.roadmap
        ? `Đã điền mục tiêu và chạy xong mô hình. Cần khoảng ${simRes.roadmap.weeks_needed} tuần với định mức ${simRes.roadmap.target_kcal} kilo calo mỗi ngày; nguy cơ thay đổi ${simRes.delta_prob_pct} phần trăm.`
        : "Đã chạy mô hình giả lập và lập lộ trình mục tiêu cho bạn.";
      speakVoiceReply(simMsg, handsFreeMode, true);
      return;
    }

    if (action === "checklist_update") {
      openCareSubTab("plan");
      const allChecks = Array.from(document.querySelectorAll("#daily-checklist input"));
      const checkedNames = [];
      if (hasCmd(noAcc, ["hoan thanh het", "tat ca", "danh dau het"])) {
        allChecks.forEach((c) => { c.checked = true; checkedNames.push(c.value); });
      } else if (hasCmd(noAcc, ["bo het checklist", "xoa het checklist", "bo tich tat ca"])) {
        allChecks.forEach((c) => { c.checked = false; });
      } else {
        const uncheck = hasCmd(noAcc, ["bo tich", "chua lam", "bo danh dau"]);
        const keyMap = [
          ["do duong", "Đo đường huyết đúng giờ"],
          ["uong thuoc", "Uống thuốc đúng cữ quy định"],
          ["an rau", "Ăn rau xanh trước khi ăn tinh bột"],
          ["di bo", "Đi bộ nhẹ 30 phút sau bữa ăn"],
          ["uong du nuoc|nuoc loc", "Uống đủ 1.5 – 2 lít nước lọc"],
          ["ban chan", "Kiểm tra bàn chân trước khi ngủ"],
        ];
        allChecks.forEach((c) => {
          for (const [pat, label] of keyMap) {
            if (c.value === label && new RegExp(pat, "i").test(noAcc)) {
              c.checked = !uncheck;
              checkedNames.push(label);
            }
          }
        });
      }
      updateChecklistUI();
      saveCurrentProfileState();
      const scoreTxt = document.getElementById("checklist-score")?.textContent || "";
      const msg = checkedNames.length
        ? `Đã cập nhật checklist: ${checkedNames.join(", ")}. ${scoreTxt}.`
        : `${scoreTxt}.`;
      setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ⚡ ${escapeHtml(msg)}`);
      speakVoiceReply(msg, handsFreeMode);
      return;
    }

    if (action === "grocery_read") {
      openCareSubTab("plan");
      await refreshGroceryList();
      const cats = Array.from(document.querySelectorAll("#grocery-list-grid .grocery-cat")).map((cat) => {
        const h = cat.querySelector("h4")?.textContent?.trim() || "";
        const items = Array.from(cat.querySelectorAll("li")).map((li) => li.textContent.trim()).join(", ");
        return `${h}: ${items}`;
      }).join(". ");
      const msg = cats ? `Danh sách đi chợ cho 7 ngày: ${cats}.` : "Đã mở danh sách đi chợ.";
      setVoiceStatus(`🎙️ "${escapeHtml(text)}" → 🔊 Đang đọc Danh sách đi chợ...`);
      speakVoiceReply(msg, handsFreeMode, true);
      return;
    }
    if (action === "grocery_refresh") {
      openCareSubTab("plan");
      await refreshGroceryList();
      const msg = "Đã cập nhật lại giỏ đi chợ theo thực đơn 7 ngày.";
      setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ⚡ ${msg}`);
      speakVoiceReply(msg, handsFreeMode);
      return;
    }
    if (action === "plan_download_sheet") {
      openCareSubTab("plan");
      document.getElementById("btn-download-sheet")?.click();
      const msg = "Đang tải phiếu chăm sóc và lịch lộ trình về máy.";
      setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ⚡ ${msg}`);
      speakVoiceReply(msg, handsFreeMode);
      return;
    }

    if (action === "plan_export_ics") {
      openCareSubTab("plan");
      document.getElementById("btn-plan-export-ics")?.click();
      const msg = "Đang xuất Lịch Mục tiêu 7 ngày sang Google Calendar.";
      setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ⚡ ${msg}`);
      speakVoiceReply(msg, handsFreeMode);
      return;
    }
    if (action === "menu_day_read") {
      openCareSubTab("plan");
      if (!lastWeeklyMenuRows || !lastWeeklyMenuRows.length) {
        await loadDiabetesToolsMeta();
      }
      const rows = lastWeeklyMenuRows || [];
      let dayPattern = /chu nhat/i;
      if (/thu\s*(?:2|hai)/i.test(noAcc)) dayPattern = /thứ 2/i;
      else if (/thu\s*(?:3|ba)/i.test(noAcc)) dayPattern = /thứ 3/i;
      else if (/thu\s*(?:4|tu|bon)/i.test(noAcc)) dayPattern = /thứ 4/i;
      else if (/thu\s*(?:5|nam)/i.test(noAcc)) dayPattern = /thứ 5/i;
      else if (/thu\s*(?:6|sau)/i.test(noAcc)) dayPattern = /thứ 6/i;
      else if (/thu\s*(?:7|bay)/i.test(noAcc)) dayPattern = /thứ 7/i;
      const found = rows.find((r) => dayPattern.test(r.day));
      const msg = found
        ? `${found.day}: sáng ${found.breakfast}, trưa ${found.lunch}, tối ${found.dinner}.`
        : "Không tìm thấy ngày thực đơn yêu cầu.";
      setVoiceStatus(`🎙️ "${escapeHtml(text)}" → 🔊 ${escapeHtml(msg)}`);
      speakVoiceReply(msg, handsFreeMode, true);
      return;
    }

    if (action === "menu_generate" || action === "menu_read" || action === "menu_tab") {
      openCareSubTab("plan");
      if (/mien bac/i.test(noAcc)) document.getElementById("menu-style").value = "north";
      else if (/mien nam/i.test(noAcc)) document.getElementById("menu-style").value = "south";
      else if (/thanh dam|it thit|chay/i.test(noAcc)) document.getElementById("menu-style").value = "light_veg";
      else if (/nhanh/i.test(noAcc)) document.getElementById("menu-style").value = "quick";

      document.querySelectorAll("#menu-exclude-box input").forEach((c) => {
        if (c.value === "seafood" && /(?:kieng|khong|tranh)\s*hai san/i.test(noAcc)) c.checked = true;
        if (c.value === "beef" && /(?:kieng|khong|tranh)\s*(?:thit\s*)?bo/i.test(noAcc)) c.checked = true;
        if (c.value === "noodle" && /(?:kieng|khong|tranh|it)\s*(?:do nuoc|bun|pho)/i.test(noAcc)) c.checked = true;
      });

      if (action === "menu_generate") {
        setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ⚡ Agent đang cào và lọc thực đơn 7 ngày mới...`);
        await runAgentMenuGenerator(true);
        const msg = "Đã tạo xong thực đơn 7 ngày mới và cập nhật danh sách đi chợ.";
        speakVoiceReply(msg, handsFreeMode);
      } else if (action === "menu_read") {
        if (!lastWeeklyMenuRows || !lastWeeklyMenuRows.length) {
          await loadDiabetesToolsMeta();
        }
        const allDays = (lastWeeklyMenuRows || []).map((r) => `${r.day}: sáng ${r.breakfast}, trưa ${r.lunch}, tối ${r.dinner}`).join(". ");
        const msg = allDays ? `Thực đơn 7 ngày của bạn: ${allDays}.` : "Đã mở Thực đơn 7 ngày nhưng chưa có dữ liệu món ăn.";
        setVoiceStatus(`🎙️ "${escapeHtml(text)}" → 🔊 Đang đọc đủ Thực đơn 7 ngày...`);
        speakVoiceReply(msg, handsFreeMode, true);
      } else {
        const msg = "Đã mở Thực đơn 7 ngày và Danh sách đi chợ.";
        setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ⚡ ${msg}`);
        speakVoiceReply(msg, handsFreeMode);
      }
      return;
    }

    if (action === "checkups_export") {
      openCareSubTab("checkups");
      document.getElementById("btn-export-checkup-ics")?.click();
      const msg = "Đang xuất file Lịch Tái khám định kỳ sang Google Calendar.";
      setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ⚡ ${msg}`);
      speakVoiceReply(msg, handsFreeMode);
      return;
    }
    if (action === "checkup_update") {
      openCareSubTab("checkups");
      let targetCid = "rx_visit";
      if (/hba1c|a1c/i.test(noAcc)) targetCid = "hba1c";
      else if (/than|egfr/i.test(noAcc)) targetCid = "renal";
      else if (/mo mau|lipid/i.test(noAcc)) targetCid = "lipid";
      else if (/mat|vong mac/i.test(noAcc)) targetCid = "eye";

      if (!profileStore[activeProfileKey].checkupDates) {
        profileStore[activeProfileKey].checkupDates = {};
      }
      profileStore[activeProfileKey].checkupDates[targetCid] = intent.dateYmd;
      saveCurrentProfileState();
      renderCheckups();
      const updated = getComputedCheckups().find((x) => x.id === targetCid);
      const msg = updated
        ? `Đã cập nhật ngày khám ${updated.name} là ${intent.dateYmd}. Hẹn tái khám tiếp theo vào ngày ${updated.nextDate}.`
        : `Đã cập nhật ngày khám ${intent.dateYmd}.`;
      setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ⚡ ${escapeHtml(msg)}`);
      speakVoiceReply(msg, handsFreeMode);
      return;
    }
    if (action === "checkups_read") {
      openCareSubTab("checkups");
      const items = getComputedCheckups();
      const summary = items.map((c) => `${c.name} còn ${c.daysLeft} ngày`).join(". ");
      setVoiceStatus(`🎙️ "${escapeHtml(text)}" → 🔊 Đang đọc Lịch Tái khám...`);
      speakVoiceReply(`Lịch tái khám định kỳ: ${summary}.`, handsFreeMode, true);
      return;
    }
    if (action === "checkups_tab") {
      openCareSubTab("checkups");
      const msg = "Đã mở bảng Theo dõi Lịch Tái khám định kỳ.";
      setVoiceStatus(`🎙️ "${escapeHtml(text)}" → ⚡ ${msg}`);
      speakVoiceReply(msg, handsFreeMode);
      return;
    }

    switchTab("diabetes");
    const qToSend = action === "eval_all"
      ? "Bác sĩ đánh giá giúp tôi toàn diện tình trạng đường huyết và nguy cơ mắc bệnh đái tháo đường dựa trên các chỉ số hiện tại."
      : text;
    setVoiceStatus(`🎙️ "${escapeHtml(text)}" → 💬 Đang hỏi Bác sĩ AI...`);
    const res = await sendQuery(qToSend);
    if (res && res.doctor_response) {
      speakVoiceReply(res.doctor_response, handsFreeMode, true);
    } else if (handsFreeMode) {
      setTimeout(startVoiceRecognition, 450);
    }
  }

  function startVoiceRecognition() {
    if (!SpeechRec) {
      alert("Trình duyệt của bạn chưa hỗ trợ nhận diện giọng nói. Hãy mở trên Chrome hoặc Edge bản mới nhất nhé!");
      return;
    }
    if (voiceSpeakingNow) {
      stopCurrentTts();
    }
    if (activeRecognition) {
      try { activeRecognition.stop(); } catch (_e) {}
      return;
    }
    const rec = new SpeechRec();
    rec.lang = "vi-VN";
    rec.interimResults = false;
    rec.maxAlternatives = 1;
    activeRecognition = rec;
    [btnVoiceInput, btnGlobalVoice].forEach((b) => {
      if (b) { b.classList.add("listening"); b.textContent = "🔴 Đang nghe..."; }
    });
    setVoiceStatus("🎙️ Đang lắng nghe lệnh hoặc câu hỏi của bạn...", true);

    rec.onresult = (event) => {
      const transcript = event.results?.[0]?.[0]?.transcript || "";
      if (transcript.trim()) {
        executeVoiceIntent(transcript.trim());
      }
    };
    rec.onerror = (ev) => {
      if (ev.error === "not-allowed") {
        handsFreeMode = false;
        btnVoiceHandsFree?.classList.remove("active");
        alert("Vui lòng cho phép trình duyệt truy cập Micro để dùng điều khiển bằng giọng nói.");
      } else if (ev.error === "no-speech" && handsFreeMode && !voiceSpeakingNow) {
        setTimeout(() => {
          if (handsFreeMode && !activeRecognition && !voiceSpeakingNow) startVoiceRecognition();
        }, 450);
      }
    };
    rec.onend = () => {
      activeRecognition = null;
      if (btnVoiceInput) { btnVoiceInput.classList.remove("listening"); btnVoiceInput.textContent = "🎤 Nói"; }
      if (btnGlobalVoice) { btnGlobalVoice.classList.remove("listening"); btnGlobalVoice.textContent = "🎙️ Trợ lý Giọng nói"; }
    };
    try {
      rec.start();
    } catch (_e) {
      activeRecognition = null;
    }
  }

  [btnVoiceInput, btnGlobalVoice].forEach((b) => {
    b?.addEventListener("click", () => {
      if (activeRecognition) {
        stopAllVoiceIO(false);
        setVoiceStatus("⏸️ Đã tạm dừng lắng nghe.");
      } else {
        startVoiceRecognition();
      }
    });
  });

  btnVoiceHandsFree?.addEventListener("click", () => {
    if (!SpeechRec) {
      alert("Hãy dùng Google Chrome hoặc Microsoft Edge để bật chế độ Rảnh tay.");
      return;
    }
    handsFreeMode = !handsFreeMode;
    btnVoiceHandsFree.classList.toggle("active", handsFreeMode);
    if (handsFreeMode) {
      setVoiceStatus("🎧 Đã bật chế độ Rảnh tay liên tục — Hãy nói lệnh bất kỳ...", true);
      startVoiceRecognition();
    } else {
      stopAllVoiceIO(true);
      setVoiceStatus("🔇 Đã tắt chế độ Rảnh tay.");
    }
  });

  function applyExtractedMetricsToUI(extracted) {
    if (!extracted || Object.keys(extracted).length === 0) return;
    if (extracted.Glucose !== undefined) inpGlucose.value = Math.min(420, Math.max(40, Math.round(extracted.Glucose)));
    if (extracted.HbA1c !== undefined) {
      chkMissingA1c.checked = false;
      inpA1c.disabled = false;
      inpA1c.value = extracted.HbA1c;
    }
    if (extracted.weight_kg !== undefined) inpWeight.value = extracted.weight_kg;
    if (extracted.BloodPressure !== undefined) inpBp.value = extracted.BloodPressure;
    if (extracted.egfr !== undefined) inpEgfr.value = extracted.egfr;
    updateVitalsUI();
    saveCurrentProfileState();
    refreshSchedule();
  }

  function updateDiabetesHero(res) {
    const diag = res.diag_out;
    if (!diag) return;
    const probVal = Math.round((diag.probability || 0) * 100);
    document.getElementById("sum-prob").textContent = diag.probability_percent || `${probVal}%`;
    document.getElementById("sum-tier").textContent = diag.risk_tier || "--";
    document.getElementById("sum-comp").textContent = `${diag.complication_risk_score ?? "--"} / 100`;
    const color = probVal >= 60 ? "#fda4af" : probVal >= 30 ? "#fde047" : "#6ee7b7";
    setGauge("dia-gauge-arc", probVal, color);
  }

  async function sendQuery(queryText) {
    const q = queryText.trim();
    if (!q) return;
    const uDiv = document.createElement("div");
    uDiv.className = "msg msg-user";
    uDiv.innerHTML = `<div class="msg-avatar">🧑</div><div class="msg-bubble"><p>${escapeHtml(q)}</p></div>`;
    chatMessages.appendChild(uDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
    chatInput.value = "";
    btnSend.disabled = true;
    btnSend.textContent = "Đang phân tích...";

    try {
      const res = await apiFetch("/api/consult", {
        method: "POST",
        body: JSON.stringify({ patient: collectPatientPayload(), query: q }),
      });
      applyExtractedMetricsToUI(res.extracted_metrics);
      updateDiabetesHero(res);
      appendBotMsg(res);
      saveCurrentProfileState();
      return res;
    } catch (err) {
      appendBotMsg({
        is_emergency: true,
        doctor_response: `⚠️ Hiện không kết nối được máy chủ tư vấn: \`${err.message}\``,
      });
      return null;
    } finally {
      btnSend.disabled = false;
      btnSend.textContent = "Gửi tư vấn ➤";
    }
  }

  chatForm.addEventListener("submit", (e) => {
    e.preventDefault();
    sendQuery(chatInput.value);
  });

  document.getElementById("btn-predict-now").addEventListener("click", () => {
    sendQuery("Bác sĩ đánh giá giúp tôi toàn diện tình trạng đường huyết và nguy cơ mắc bệnh đái tháo đường dựa trên các chỉ số hiện tại.");
  });

  document.querySelectorAll("#tab-diabetes .qbtn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const preset = btn.dataset.preset;
      if (preset === "renal") {
        inpEgfr.value = 25;
        document.getElementById("inp-med").value = "Metformin";
        inpGlucose.value = 185;
        chkMissingA1c.checked = false;
        inpA1c.disabled = false;
        inpA1c.value = 8.1;
        updateVitalsUI();
      } else if (preset === "hypo") {
        inpGlucose.value = 55;
        updateVitalsUI();
      }
      sendQuery(btn.dataset.q);
    });
  });

  document.getElementById("btn-clear-chat").addEventListener("click", () => {
    chatMessages.innerHTML = "";
    document.getElementById("sum-prob").textContent = "--%";
    document.getElementById("sum-tier").textContent = "Chưa đánh giá";
    document.getElementById("sum-comp").textContent = "-- / 100";
    setGauge("dia-gauge-arc", 0, "#ffffff");
    saveCurrentProfileState();
  });

  // =========================================================================
  // CÁCH C: HỒ SƠ GIA ĐÌNH, SỔ TAY ĐƯỜNG HUYẾT, MÓN VIỆT, LỊCH 24H, WHAT-IF, 7 NGÀY
  // =========================================================================
  const PROFILE_STORAGE_KEY = "nexusai_diabetes_profiles_v1";
  const DEFAULT_PROFILES = {
    self: {
      Glucose: 145, HbA1c: 7.2, missingA1c: false, weight: 68, height: 165, age: 48,
      egfr: 75, bp: 126, med: "Metformin", htn: false, hd: false, smoke: false, active: true,
      symptoms: ["Khát nước nhiều", "Tiểu nhiều lần"],
      checklist: [],
      customMeds: [
        { name: "Metformin 500mg", dose: "1 viên", time: "07:15", relation: "Trong hoặc ngay sau ăn", note: "Cữ sáng" },
        { name: "Metformin 500mg", dose: "1 viên", time: "19:00", relation: "Trong hoặc ngay sau ăn", note: "Cữ tối" },
      ],
      calDoneDate: "",
      calDoneKeys: [],
      logbook: [
        { date: "3 ngày trước", ctx: "Lúc đói sáng", val: 132, note: "Trước ăn sáng" },
        { date: "2 ngày trước", ctx: "Sau ăn 2 giờ", val: 174, note: "Sau ăn trưa" },
        { date: "Hôm qua", ctx: "Lúc đói sáng", val: 128, note: "Ngủ đủ giấc" },
        { date: "Hôm nay", ctx: "Lúc đói sáng", val: 145, note: "Đo buổi sáng" },
      ],
    },
    dad: {
      Glucose: 168, HbA1c: 7.8, missingA1c: false, weight: 72, height: 168, age: 66,
      egfr: 52, bp: 144, med: "Gliclazide (Sulfonylurea)", htn: true, hd: false, smoke: false, active: true,
      symptoms: ["Tiểu nhiều lần", "Mệt mỏi"],
      checklist: [],
      customMeds: [
        { name: "Gliclazide MR 30mg", dose: "1 viên", time: "06:40", relation: "Trước ăn 20–30 phút", note: "Bắt buộc ăn sáng sau uống" },
        { name: "Metformin 500mg", dose: "1 viên", time: "19:00", relation: "Trong hoặc ngay sau ăn", note: "Theo dõi eGFR định kỳ" },
      ],
      calDoneDate: "",
      calDoneKeys: [],
      logbook: [
        { date: "3 ngày trước", ctx: "Lúc đói sáng", val: 158, note: "Trước uống thuốc" },
        { date: "2 ngày trước", ctx: "Sau ăn 2 giờ", val: 196, note: "Ăn bún bò" },
        { date: "Hôm qua", ctx: "Lúc đói sáng", val: 162, note: "Đo buổi sáng" },
        { date: "Hôm nay", ctx: "Lúc đói sáng", val: 168, note: "Cần theo dõi thêm" },
      ],
    },
    mom: {
      Glucose: 124, HbA1c: 6.4, missingA1c: false, weight: 56, height: 156, age: 62,
      egfr: 68, bp: 132, med: "Metformin", htn: true, hd: false, smoke: false, active: true,
      symptoms: [],
      checklist: [],
      customMeds: [
        { name: "Metformin 500mg", dose: "1 viên", time: "07:15", relation: "Trong hoặc ngay sau ăn", note: "Uống sau ăn sáng" },
      ],
      calDoneDate: "",
      calDoneKeys: [],
      logbook: [
        { date: "2 ngày trước", ctx: "Lúc đói sáng", val: 118, note: "Ổn định" },
        { date: "Hôm qua", ctx: "Sau ăn 2 giờ", val: 146, note: "Ăn cơm gạo lứt" },
        { date: "Hôm nay", ctx: "Lúc đói sáng", val: 124, note: "Đi bộ sáng 30p" },
      ],
    },
  };

  let activeProfileKey = "self";
  let profileStore = (() => {
    try {
      const raw = localStorage.getItem(PROFILE_STORAGE_KEY);
      if (raw) return { ...DEFAULT_PROFILES, ...JSON.parse(raw) };
    } catch (_e) {}
    return JSON.parse(JSON.stringify(DEFAULT_PROFILES));
  })();

  function getChecklistChecked() {
    return Array.from(document.querySelectorAll("#daily-checklist input:checked")).map((c) => c.value);
  }

  function updateChecklistUI() {
    const cnt = getChecklistChecked().length;
    const total = document.querySelectorAll("#daily-checklist input").length || 6;
    const el = document.getElementById("checklist-score");
    if (el) el.textContent = `Hoàn thành: ${cnt} / ${total} mục hôm nay`;
  }

  function saveCurrentProfileState() {
    const syms = Array.from(document.querySelectorAll("#symptoms-box input:checked")).map((c) => c.value);
    const cur = profileStore[activeProfileKey] || {};
    const ageVal = readOptionalNumber(inpAge);
    profileStore[activeProfileKey] = {
      ...cur,
      Glucose: parseFloat(inpGlucose.value) || 145,
      HbA1c: readOptionalNumber(inpA1c),
      missingA1c: chkMissingA1c.checked,
      weight: readOptionalNumber(inpWeight),
      height: readOptionalNumber(inpHeight),
      age: ageVal !== null ? Math.round(ageVal) : null,
      egfr: readOptionalNumber(inpEgfr),
      bp: readOptionalNumber(inpBp),
      med: inpMed.value,
      htn: document.getElementById("chk-htn").checked,
      hd: document.getElementById("chk-hd").checked,
      smoke: document.getElementById("chk-smoke").checked,
      active: document.getElementById("chk-active").checked,
      symptoms: syms,
      checklist: getChecklistChecked(),
      logbook: cur.logbook || [],
    };
    try {
      localStorage.setItem(PROFILE_STORAGE_KEY, JSON.stringify(profileStore));
    } catch (_e) {}
  }

  function loadProfileIntoUI(key) {
    activeProfileKey = key;
    const p = profileStore[key] || DEFAULT_PROFILES.self;
    inpGlucose.value = p.Glucose ?? 145;
    chkMissingA1c.checked = !!p.missingA1c;
    inpA1c.disabled = chkMissingA1c.checked;
    inpA1c.value = p.HbA1c === null ? "" : (p.HbA1c ?? 7.2);
    inpWeight.value = p.weight === null ? "" : (p.weight ?? 68);
    inpHeight.value = p.height === null ? "" : (p.height ?? 165);
    inpAge.value = p.age === null ? "" : (p.age ?? 48);
    inpEgfr.value = p.egfr === null ? "" : (p.egfr ?? 75);
    inpBp.value = p.bp === null ? "" : (p.bp ?? 126);
    inpMed.value = p.med ?? "Metformin";
    document.getElementById("chk-htn").checked = !!p.htn;
    document.getElementById("chk-hd").checked = !!p.hd;
    document.getElementById("chk-smoke").checked = !!p.smoke;
    document.getElementById("chk-active").checked = p.active !== false;

    const symSet = new Set(p.symptoms || []);
    document.querySelectorAll("#symptoms-box input").forEach((c) => {
      c.checked = symSet.has(c.value);
    });
    const chkSet = new Set(p.checklist || []);
    document.querySelectorAll("#daily-checklist input").forEach((c) => {
      c.checked = chkSet.has(c.value);
    });
    updateVitalsUI();
    updateChecklistUI();
    renderLogbook();
    if (typeof renderPrescribedMeds === "function") renderPrescribedMeds();
    if (typeof renderCheckups === "function") renderCheckups();
    refreshSchedule();
  }

  profileSelect?.addEventListener("change", () => {
    saveCurrentProfileState();
    loadProfileIntoUI(profileSelect.value);
  });

  // Care hub tabs
  let toolsMetaLoaded = false;
  document.querySelectorAll("#care-tabs .care-tab").forEach((btn) => {
    btn.addEventListener("click", () => {
      const target = btn.dataset.ctab;
      document.querySelectorAll("#care-tabs .care-tab").forEach((b) => b.classList.toggle("active", b === btn));
      document.querySelectorAll(".care-pane").forEach((p) => p.classList.toggle("active", p.id === `cpane-${target}`));
      if ((target === "food" || target === "plan") && !toolsMetaLoaded) loadDiabetesToolsMeta();
      if (target === "schedule") refreshSchedule();
    });
  });

  // 1. Sổ tay đường huyết + biểu đồ SVG
  function renderLogbook() {
    const entries = (profileStore[activeProfileKey]?.logbook) || [];
    const statsEl = document.getElementById("log-stats");
    const chartEl = document.getElementById("log-chart-box");
    const tableEl = document.getElementById("log-table-box");
    if (!entries.length) {
      statsEl.innerHTML = "";
      chartEl.innerHTML = `<p class="sub-note">Chưa có lần đo nào. Hãy nhập chỉ số ở cột bên trái.</p>`;
      tableEl.innerHTML = "";
      return;
    }

    const vals = entries.map((e) => Number(e.val) || 0);
    const avg = vals.reduce((a, b) => a + b, 0) / vals.length;
    const estA1c = (avg + 46.7) / 28.7;
    const inTarget = vals.filter((v) => v >= 70 && v <= 180).length;
    const tirPct = Math.round((inTarget / vals.length) * 100);

    statsEl.innerHTML = `
      <div class="log-kpi"><span>Trung bình</span><strong>${avg.toFixed(0)} mg/dL</strong></div>
      <div class="log-kpi"><span>HbA1c ước tính</span><strong>~${estA1c.toFixed(1)}%</strong></div>
      <div class="log-kpi"><span>Trong mục tiêu</span><strong>${tirPct}% (${inTarget}/${vals.length})</strong></div>
    `;

    const w = Math.max(460, entries.length * 64);
    const h = 155;
    const maxV = Math.max(220, ...vals) + 20;
    const barW = 28;
    const y130 = h - 22 - (130 / maxV) * (h - 38);
    const y180 = h - 22 - (180 / maxV) * (h - 38);

    const bars = entries.map((e, i) => {
      const x = 34 + i * ((w - 50) / Math.max(1, entries.length));
      const bh = Math.max(6, (e.val / maxV) * (h - 38));
      const y = h - 22 - bh;
      const color = e.val < 70 || e.val > 180 ? "#e11d48" : e.val <= 130 ? "#0d9488" : "#d97706";
      return `
        <rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${barW}" height="${bh.toFixed(1)}" rx="6" fill="${color}" opacity="0.88" />
        <text x="${(x + barW / 2).toFixed(1)}" y="${(y - 4).toFixed(1)}" text-anchor="middle" font-size="10" font-weight="700" fill="#0f172a">${e.val}</text>
        <text x="${(x + barW / 2).toFixed(1)}" y="${h - 7}" text-anchor="middle" font-size="9" fill="#64748b">${escapeHtml(String(e.date).slice(0, 8))}</text>
      `;
    }).join("");

    chartEl.innerHTML = `
      <svg width="100%" viewBox="0 0 ${w} ${h}" style="min-width:420px;display:block;">
        <line x1="20" y1="${y130.toFixed(1)}" x2="${w - 10}" y2="${y130.toFixed(1)}" stroke="#0d9488" stroke-dasharray="4 3" stroke-width="1.2" />
        <line x1="20" y1="${y180.toFixed(1)}" x2="${w - 10}" y2="${y180.toFixed(1)}" stroke="#d97706" stroke-dasharray="4 3" stroke-width="1.2" />
        <text x="6" y="${(y130 - 2).toFixed(1)}" font-size="9" fill="#0f766e">130</text>
        <text x="6" y="${(y180 - 2).toFixed(1)}" font-size="9" fill="#b45309">180</text>
        ${bars}
      </svg>
    `;

    tableEl.innerHTML = `
      <table class="clean-table">
        <thead><tr><th>Thời điểm</th><th>Glucose</th><th>Bối cảnh</th><th>Ghi chú</th><th></th></tr></thead>
        <tbody>
          ${entries.slice().reverse().map((e, revIdx) => {
            const realIdx = entries.length - 1 - revIdx;
            const mmol = (e.val / 18.018).toFixed(1);
            return `<tr>
              <td>${escapeHtml(e.date)}</td>
              <td><strong>${e.val} mg/dL</strong> <small>(${mmol} mmol/L)</small></td>
              <td>${escapeHtml(e.ctx)}</td>
              <td>${escapeHtml(e.note || "")}</td>
              <td><button type="button" class="fb-btn log-del" data-idx="${realIdx}">✕</button></td>
            </tr>`;
          }).join("")}
        </tbody>
      </table>
    `;
    tableEl.querySelectorAll(".log-del").forEach((b) => {
      b.addEventListener("click", () => {
        const idx = parseInt(b.dataset.idx, 10);
        profileStore[activeProfileKey].logbook.splice(idx, 1);
        saveCurrentProfileState();
        renderLogbook();
      });
    });
  }

  document.getElementById("btn-add-log")?.addEventListener("click", () => {
    const rawVal = parseFloat(document.getElementById("log-val").value);
    if (!rawVal || rawVal <= 0) return;
    const unit = document.getElementById("log-unit").value;
    const mgdl = unit === "mmol/L" ? Math.round(rawVal * 18.018) : Math.round(rawVal);
    const ctx = document.getElementById("log-ctx").value;
    const note = document.getElementById("log-note").value.trim();
    const now = new Date();
    const label = `${String(now.getHours()).padStart(2, "0")}:${String(now.getMinutes()).padStart(2, "0")}`;
    profileStore[activeProfileKey].logbook = profileStore[activeProfileKey].logbook || [];
    profileStore[activeProfileKey].logbook.push({ date: label, ctx, val: mgdl, note });
    inpGlucose.value = Math.min(420, Math.max(40, mgdl));
    updateVitalsUI();
    saveCurrentProfileState();
    renderLogbook();
    document.getElementById("log-note").value = "";
  });

  document.getElementById("btn-reset-log")?.addEventListener("click", () => {
    const def = DEFAULT_PROFILES[activeProfileKey] || DEFAULT_PROFILES.self;
    profileStore[activeProfileKey].logbook = JSON.parse(JSON.stringify(def.logbook));
    saveCurrentProfileState();
    renderLogbook();
  });

  // 2. Agent Tra cứu & So sánh Món Việt tự do + 5. Thực đơn 7 ngày
  async function loadDiabetesToolsMeta() {
    try {
      const data = await apiFetch("/api/diabetes/tools");
      toolsMetaLoaded = true;
      const foodsObj = data.foods || {};
      const extraSuggestions = [
        "Bún đậu mắm tôm",
        "Bún riêu cua",
        "Bún bò Huế",
        "Bánh xèo",
        "Bánh cuốn chả",
        "Xôi xéo",
        "Trà sữa trân châu ít đường",
        "Cà phê đen không đường",
        "Cháo sườn",
        "Cơm gạo lứt cá hồi",
      ];
      const names = Array.from(new Set([
        ...Object.values(foodsObj).map((x) => String(x.name || "").replace(/\s*\(.*?\)/g, "").trim()),
        ...extraSuggestions,
      ])).filter(Boolean);

      const dl = document.getElementById("food-suggestions");
      if (dl) {
        dl.innerHTML = names.map((n) => `<option value="${escapeHtml(n)}"></option>`).join("");
      }

      runFoodLookup();
      runFoodCompare();

      const menuBox = document.getElementById("weekly-menu-table");
      if (menuBox && Array.isArray(data.weekly_menu)) {
        lastWeeklyMenuRows = data.weekly_menu;
        renderWeeklyMenu(lastWeeklyMenuRows, null);
        if (data.menu_report) renderMenuAgentReport(data.menu_report);
      }
    } catch (err) {
      const box = document.getElementById("food-single-card");
      if (box) box.innerHTML = `<p class="sub-note">⚠️ Không tải được danh sách món Việt (${escapeHtml(err.message)}). Hãy khởi động lại <code>run_webapp.py</code>.</p>`;
    }
  }

  function formatDishTitle(name) {
    const s = String(name || "").trim();
    return s ? s.charAt(0).toUpperCase() + s.slice(1) : "";
  }

  function formatTipsBullets(tips) {
    const raw = String(tips || "").trim();
    if (!raw) return "";
    const parts = raw
      .split(/\.\s+(?=[A-ZÀ-Ỹa-zà-ỹ0-9*])/)
      .map((x) => x.replace(/\.+$/, "").trim())
      .filter(Boolean);
    if (parts.length <= 1) {
      return `<p class="food-tip-line">💡 ${formatInline(raw)}</p>`;
    }
    return `<ul class="food-tips-list">${parts.map((p) => `<li>${formatInline(p)}.</li>`).join("")}</ul>`;
  }

  async function runFoodLookup() {
    const inp = document.getElementById("food-single-input");
    const box = document.getElementById("food-single-card");
    const btn = document.getElementById("btn-food-lookup");
    const dishName = (inp?.value || "").trim();
    if (!dishName || !box) return;
    if (btn) { btn.disabled = true; btn.textContent = "Đang tìm..."; }
    box.innerHTML = `<p class="sub-note">🤖 Agent đang tra cứu &amp; phân tích món <strong>${escapeHtml(dishName)}</strong>...</p>`;
    try {
      const res = await apiFetch("/api/diabetes/food-lookup", {
        method: "POST",
        body: JSON.stringify({ dish_name: dishName }),
      });
      const f = res.food;
      box.innerHTML = `
        <div class="food-card-top">
          <strong class="food-title">${escapeHtml(formatDishTitle(f.name))}</strong>
          <span class="agent-src-badge">${escapeHtml(f.source || "Agent")}</span>
        </div>
        <div class="food-light-line">${escapeHtml(f.light)}</div>
        <div class="food-metrics">
          <div class="log-kpi"><span>Năng lượng</span><strong>${f.kcal} kcal</strong></div>
          <div class="log-kpi"><span>Tinh bột</span><strong>${f.carb_g}g Carb</strong></div>
          <div class="log-kpi"><span>Chỉ số GI</span><strong>${f.gi}</strong></div>
        </div>
        <div class="food-tips-box">
          <div class="food-tips-head">💡 Lưu ý &amp; Cách ăn thông minh</div>
          ${formatTipsBullets(f.tips)}
        </div>
        <p class="food-walk-line">🚶 Đi bộ bù trừ gợi ý: ~${f.walk_mins} phút sau ăn 30 phút</p>
      `;
    } catch (err) {
      box.innerHTML = `<p class="sub-note">⚠️ Lỗi tra cứu Agent: ${escapeHtml(err.message)}</p>`;
    } finally {
      if (btn) { btn.disabled = false; btn.textContent = "🔍 Tìm"; }
    }
  }

  async function runFoodCompare() {
    const da = (document.getElementById("food-cmp-a")?.value || "").trim();
    const db = (document.getElementById("food-cmp-b")?.value || "").trim();
    const box = document.getElementById("food-cmp-result");
    const sumEl = document.getElementById("food-cmp-summary");
    const btn = document.getElementById("btn-food-compare");
    if (!da || !db || !box) return;
    if (btn) { btn.disabled = true; btn.textContent = "Đang phân tích 2 món..."; }
    if (sumEl) sumEl.style.display = "none";
    box.innerHTML = `<p class="sub-note">🤖 Agent đang phân tích <strong>${escapeHtml(da)}</strong> và <strong>${escapeHtml(db)}</strong>...</p>`;
    try {
      const res = await apiFetch("/api/diabetes/food-compare", {
        method: "POST",
        body: JSON.stringify({ dish_a: da, dish_b: db }),
      });
      const fa = res.dish_a;
      const fb = res.dish_b;
      if (sumEl && res.summary) {
        sumEl.style.display = "block";
        sumEl.innerHTML = `🏆 <strong>Kết luận:</strong> ${formatInline(res.summary)}`;
      }
      const cardHtml = (f, isWinner) => `
        <div class="food-cmp-card ${isWinner ? "winner" : ""}">
          <div class="food-cmp-badges">
            ${isWinner ? `<span class="winner-tag">🏆 Thân thiện hơn</span>` : `<span></span>`}
            <span class="agent-src-badge">${escapeHtml(f.source || "Agent")}</span>
          </div>
          <div class="food-title">${escapeHtml(formatDishTitle(f.name))}</div>
          <div class="food-light-line">${escapeHtml(f.light)}</div>
          <div class="food-cmp-stats">
            <span>GI: <strong>${f.gi}</strong></span>
            <span>Carb: <strong>${f.carb_g}g</strong></span>
            <span>Calo: <strong>${f.kcal} kcal</strong></span>
            <span>Đi bộ: <strong>${f.walk_mins}p</strong></span>
          </div>
          <div class="food-cmp-tips">${formatTipsBullets(f.tips)}</div>
        </div>`;
      box.innerHTML = cardHtml(fa, res.winner === "A") + cardHtml(fb, res.winner === "B");
    } catch (err) {
      box.innerHTML = `<p class="sub-note">⚠️ Lỗi so sánh Agent: ${escapeHtml(err.message)}</p>`;
    } finally {
      if (btn) { btn.disabled = false; btn.textContent = "🤖 Agent Tìm & So sánh"; }
    }
  }

  document.getElementById("btn-food-lookup")?.addEventListener("click", runFoodLookup);
  document.getElementById("food-single-input")?.addEventListener("keydown", (e) => {
    if (e.key === "Enter") { e.preventDefault(); runFoodLookup(); }
  });
  document.getElementById("btn-food-compare")?.addEventListener("click", runFoodCompare);
  ["food-cmp-a", "food-cmp-b"].forEach((id) => {
    document.getElementById(id)?.addEventListener("keydown", (e) => {
      if (e.key === "Enter") { e.preventDefault(); runFoodCompare(); }
    });
  });
  document.querySelectorAll(".food-preset-cmp").forEach((b) => {
    b.addEventListener("click", () => {
      const ia = document.getElementById("food-cmp-a");
      const ib = document.getElementById("food-cmp-b");
      if (ia) ia.value = b.dataset.a;
      if (ib) ib.value = b.dataset.b;
      runFoodCompare();
    });
  });

  // 3. ĐƠN THUỐC BÁC SĨ KÊ & LỊCH NHẮC NHỞ KIỂU GOOGLE CALENDAR
  let lastScheduleRows = [];
  let remindersEnabled = false;
  let notifiedTodayKeys = new Set();

  function getTodayStr() {
    const d = new Date();
    return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
  }

  function getActiveCustomMeds() {
    const p = profileStore[activeProfileKey];
    if (!p) return [];
    if (!Array.isArray(p.customMeds)) {
      p.customMeds = defaultMedsFromPrimary(inpMed.value);
    }
    return p.customMeds;
  }

  function defaultMedsFromPrimary(medVal) {
    const low = (medVal || "").toLowerCase();
    if (low.includes("metformin")) {
      return [
        { name: "Metformin 500mg", dose: "1 viên", time: "07:15", relation: "Trong hoặc ngay sau ăn", note: "Liều sáng" },
        { name: "Metformin 500mg", dose: "1 viên", time: "19:00", relation: "Trong hoặc ngay sau ăn", note: "Liều tối" },
      ];
    }
    if (low.includes("empagliflozin") || low.includes("sglt2")) {
      return [
        { name: "Empagliflozin 10mg (SGLT2i)", dose: "1 viên", time: "07:00", relation: "Buổi sáng kèm cốc nước đầy", note: "Uống đủ 2L nước/ngày" },
      ];
    }
    if (low.includes("gliclazide") || low.includes("sulfonylurea")) {
      return [
        { name: "Gliclazide MR 30mg", dose: "1 viên", time: "06:40", relation: "Trước ăn 20–30 phút", note: "Không bỏ bữa sáng" },
      ];
    }
    if (low.includes("insulin")) {
      return [
        { name: "Insulin sáng", dose: "Theo chỉ định", time: "06:45", relation: "Trước ăn 20–30 phút", note: "Đo đường trước tiêm" },
        { name: "Insulin nền tối", dose: "Theo chỉ định", time: "21:30", relation: "Trước khi đi ngủ", note: "Luân phiên vị trí tiêm" },
      ];
    }
    return [];
  }

  function renderPrescribedMeds() {
    const box = document.getElementById("rx-list-box");
    const alertBox = document.getElementById("prescribed-meds-alert");
    if (!box) return;
    const meds = getActiveCustomMeds();
    const egfr = readOptionalNumber(inpEgfr);
    const hasMetformin = meds.some((m) => (m.name || "").toLowerCase().includes("metformin"));

    if (alertBox) {
      if (egfr !== null && egfr < 30 && hasMetformin) {
        alertBox.style.display = "block";
        alertBox.textContent = `⛔ Cảnh báo thận: eGFR = ${egfr} < 30 — Trong đơn đang có Metformin, cần hỏi bác sĩ đổi thuốc an toàn thận!`;
      } else {
        alertBox.style.display = "none";
      }
    }

    if (!meds.length) {
      box.innerHTML = `<p class="sub-note">Chưa có thuốc nào trong đơn. Bạn có thể nhập tên thuốc bác sĩ kê ở phía trên để thêm vào Lịch nhắc nhở.</p>`;
      return;
    }

    box.innerHTML = meds.map((m, idx) => `
      <div class="rx-item">
        <div class="rx-item-info">
          <strong>${escapeHtml(m.name)}</strong> ${m.dose ? `<span class="val-pill" style="font-size:0.7rem;padding:1px 7px;">${escapeHtml(m.dose)}</span>` : ""}
          <div class="rx-item-meta">${escapeHtml(m.relation || "")}${m.note ? ` • ${escapeHtml(m.note)}` : ""}</div>
        </div>
        <div class="rx-item-controls">
          <input type="time" class="text-input rx-time-inline" data-rxidx="${idx}" value="${escapeHtml(m.time || "07:15")}" title="Sửa nhanh giờ uống" />
          <button type="button" class="fb-btn rx-del-btn" data-rxidx="${idx}" title="Xóa khỏi đơn">✕</button>
        </div>
      </div>
    `).join("");

    box.querySelectorAll(".rx-time-inline").forEach((inp) => {
      inp.addEventListener("change", () => {
        const i = parseInt(inp.dataset.rxidx, 10);
        if (meds[i]) {
          meds[i].time = inp.value || "07:15";
          saveCurrentProfileState();
          refreshSchedule();
        }
      });
    });

    box.querySelectorAll(".rx-del-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const i = parseInt(btn.dataset.rxidx, 10);
        meds.splice(i, 1);
        saveCurrentProfileState();
        renderPrescribedMeds();
        refreshSchedule();
      });
    });
  }

  document.getElementById("btn-add-rx")?.addEventListener("click", () => {
    const nameEl = document.getElementById("rx-name");
    const doseEl = document.getElementById("rx-dose");
    const timeEl = document.getElementById("rx-time");
    const relEl = document.getElementById("rx-relation");
    const noteEl = document.getElementById("rx-note");
    const name = (nameEl?.value || "").trim();
    if (!name) return;

    const meds = getActiveCustomMeds();
    meds.push({
      name,
      dose: (doseEl?.value || "").trim(),
      time: timeEl?.value || "07:15",
      relation: relEl?.value || "Trong hoặc ngay sau ăn",
      note: (noteEl?.value || "").trim(),
    });
    saveCurrentProfileState();
    renderPrescribedMeds();
    refreshSchedule();
    if (nameEl) nameEl.value = "";
    if (noteEl) noteEl.value = "";
  });

  document.getElementById("btn-reset-meds")?.addEventListener("click", () => {
    profileStore[activeProfileKey].customMeds = defaultMedsFromPrimary(inpMed.value);
    saveCurrentProfileState();
    renderPrescribedMeds();
    refreshSchedule();
  });

  inpEgfr?.addEventListener("input", () => {
    if (typeof profileStore !== "undefined") renderPrescribedMeds();
  });

  function buildGoogleCalUrl(row, profLabel) {
    const d = new Date();
    const ymd = `${d.getFullYear()}${String(d.getMonth() + 1).padStart(2, "0")}${String(d.getDate()).padStart(2, "0")}`;
    const [hhStr, mmStr] = String(row["Khung giờ"] || "07:00").split(":");
    const hh = String(parseInt(hhStr, 10) || 7).padStart(2, "0");
    const mm = String(parseInt(mmStr, 10) || 0).padStart(2, "0");
    const startDt = `${ymd}T${hh}${mm}00`;
    const endDate = new Date(d.getFullYear(), d.getMonth(), d.getDate(), parseInt(hh, 10), (parseInt(mm, 10) + 15), 0);
    const eYmd = `${endDate.getFullYear()}${String(endDate.getMonth() + 1).padStart(2, "0")}${String(endDate.getDate()).padStart(2, "0")}`;
    const endDt = `${eYmd}T${String(endDate.getHours()).padStart(2, "0")}${String(endDate.getMinutes()).padStart(2, "0")}00`;

    const params = new URLSearchParams({
      action: "TEMPLATE",
      text: `${row["Hoạt động"]} [${profLabel}]`,
      dates: `${startDt}/${endDt}`,
      details: `${row["Lưu ý"]}\n(Tạo bởi NexusAI Diabetes Care)`,
      recur: "RRULE:FREQ=DAILY",
    });
    return `https://calendar.google.com/calendar/render?${params.toString()}`;
  }

  function getCalDoneSet() {
    const p = profileStore[activeProfileKey];
    const today = getTodayStr();
    if (!p) return new Set();
    if (p.calDoneDate !== today) {
      p.calDoneDate = today;
      p.calDoneKeys = [];
    }
    return new Set(p.calDoneKeys || []);
  }

  function timeToMinutes(hhmm) {
    const [h, m] = String(hhmm || "00:00").split(":").map((x) => parseInt(x, 10) || 0);
    return h * 60 + m;
  }

  async function refreshSchedule() {
    const grid = document.getElementById("sched-grid");
    const sum = document.getElementById("sched-summary");
    if (!grid) return;
    const med = inpMed.value;
    const glucose = parseFloat(inpGlucose.value) || 145;
    const customMeds = getActiveCustomMeds();
    const profLabel = profileSelect?.options[profileSelect.selectedIndex]?.text || "Bản thân";
    try {
      const res = await apiFetch("/api/diabetes/schedule", {
        method: "POST",
        body: JSON.stringify({
          medication: med,
          glucose,
          custom_meds: customMeds,
          profile_label: profLabel,
        }),
      });
      lastScheduleRows = res.schedule || [];
      if (sum) sum.textContent = `📅 Lịch Nhắc nhở Hôm nay (${profLabel}) — ${res.medication}`;
      renderCalendarTimeline(profLabel);
    } catch (err) {
      grid.innerHTML = `<p class="sub-note">⚠️ Không tải được lịch 24h (${escapeHtml(err.message)}). Hãy khởi động lại <code>run_webapp.py</code>.</p>`;
    }
  }

  function renderCalendarTimeline(profLabel) {
    const grid = document.getElementById("sched-grid");
    const nowBadge = document.getElementById("cal-now-badge");
    if (!grid) return;
    const now = new Date();
    const nowMins = now.getHours() * 60 + now.getMinutes();
    const nowStr = `${String(now.getHours()).padStart(2, "0")}:${String(now.getMinutes()).padStart(2, "0")}`;
    if (nowBadge) {
      nowBadge.textContent = `🕒 Giờ hiện tại: ${nowStr} • ${remindersEnabled ? "🔔 Đang bật nhắc nhở tự động" : "Tắt thông báo tự động"}`;
    }

    const doneSet = getCalDoneSet();
    grid.innerHTML = lastScheduleRows.map((row) => {
      const tStr = row["Khung giờ"] || "07:00";
      const evKey = `${tStr}|${row["Hoạt động"]}`;
      const isDone = doneSet.has(evKey);
      const evMins = timeToMinutes(tStr);
      const diff = evMins - nowMins;
      let statusLabel = "Sắp tới";
      let stateCls = row["Loại"] === "med" ? "ev-med" : "";
      if (isDone) {
        statusLabel = "✓ Đã xong";
        stateCls += " ev-done";
      } else if (diff >= -5 && diff <= 30) {
        statusLabel = diff <= 2 ? "🔔 Đến giờ!" : `⏳ Còn ${diff}p`;
        stateCls += " ev-soon";
      } else if (diff < -5) {
        statusLabel = "Đã qua";
      }

      const gcalUrl = buildGoogleCalUrl(row, profLabel || "Bản thân");
      return `
        <div class="cal-event ${stateCls.trim()}">
          <div class="cal-event-time">
            <strong>${escapeHtml(tStr)}</strong>
            <span class="cal-status-pill">${escapeHtml(statusLabel)}</span>
          </div>
          <div class="cal-event-body">
            <strong>${escapeHtml(row["Hoạt động"])}</strong>
            <p>${escapeHtml(row["Lưu ý"])}</p>
          </div>
          <div class="cal-event-btns">
            <button type="button" class="fb-btn cal-done-btn ${isDone ? "voted" : ""}" data-evkey="${escapeHtml(evKey)}">
              ${isDone ? "✅ Đã hoàn thành" : "☑️ Đánh dấu xong"}
            </button>
            <a class="gcal-link-btn" href="${escapeHtml(gcalUrl)}" target="_blank" rel="noopener noreferrer">📅 + Google Calendar</a>
          </div>
        </div>
      `;
    }).join("");

    grid.querySelectorAll(".cal-done-btn").forEach((b) => {
      b.addEventListener("click", () => {
        const key = b.dataset.evkey;
        const set = getCalDoneSet();
        if (set.has(key)) set.delete(key);
        else set.add(key);
        profileStore[activeProfileKey].calDoneDate = getTodayStr();
        profileStore[activeProfileKey].calDoneKeys = Array.from(set);
        saveCurrentProfileState();
        renderCalendarTimeline(profLabel);
      });
    });
  }

  function playGentleChime() {
    try {
      const Ctx = window.AudioContext || window.webkitAudioContext;
      if (!Ctx) return;
      const ctx = new Ctx();
      const notes = [523.25, 659.25, 783.99];
      notes.forEach((freq, i) => {
        const osc = ctx.createOscillator();
        const gain = ctx.createGain();
        osc.type = "sine";
        osc.frequency.value = freq;
        const start = ctx.currentTime + i * 0.16;
        gain.gain.setValueAtTime(0.001, start);
        gain.gain.exponentialRampToValueAtTime(0.18, start + 0.03);
        gain.gain.exponentialRampToValueAtTime(0.001, start + 0.35);
        osc.connect(gain);
        gain.connect(ctx.destination);
        osc.start(start);
        osc.stop(start + 0.36);
      });
    } catch (_e) {}
  }

  function showDirectNotification(title, body) {
    const banner = document.getElementById("notify-status-banner");
    if (banner) {
      banner.style.display = "block";
      banner.textContent = `🔔 ${title} — ${body}`;
    }
    if ("Notification" in window && Notification.permission === "granted") {
      try {
        new Notification(title, { body });
      } catch (_e) {}
    }
  }

  document.getElementById("btn-toggle-notify")?.addEventListener("click", async () => {
    const btn = document.getElementById("btn-toggle-notify");
    const banner = document.getElementById("notify-status-banner");
    if (!remindersEnabled) {
      if ("Notification" in window && Notification.permission === "default") {
        await Notification.requestPermission();
      }
      remindersEnabled = true;
      if (btn) btn.textContent = "🔕 Tắt nhắc giờ trên máy";
      if (banner) {
        banner.style.display = "block";
        banner.textContent = "✅ Đã bật nhắc giờ tự động! Trình duyệt sẽ phát chuông & popup khi đến giờ uống thuốc / đo đường.";
      }
    } else {
      remindersEnabled = false;
      if (btn) btn.textContent = "🔔 Bật nhắc giờ trên máy";
      if (banner) banner.style.display = "none";
    }
    const profLabel = profileSelect?.options[profileSelect.selectedIndex]?.text || "Bản thân";
    renderCalendarTimeline(profLabel);
  });

  document.getElementById("btn-test-chime")?.addEventListener("click", async () => {
    if ("Notification" in window && Notification.permission === "default") {
      await Notification.requestPermission();
    }
    playGentleChime();
    showDirectNotification("⏰ Nhắc giờ Thuốc Tiểu đường (Thử nghiệm)", "Đến giờ uống thuốc / đo đường huyết — Hãy uống nước đầy đủ nhé!");
  });

  document.getElementById("btn-export-ics")?.addEventListener("click", async () => {
    const profLabel = profileSelect?.options[profileSelect.selectedIndex]?.text || "Bản thân";
    try {
      const res = await apiFetch("/api/diabetes/calendar-ics", {
        method: "POST",
        body: JSON.stringify({
          medication: inpMed.value,
          glucose: parseFloat(inpGlucose.value) || 145,
          custom_meds: getActiveCustomMeds(),
          profile_label: profLabel,
        }),
      });
      const blob = new Blob([res.ics_content], { type: "text/calendar;charset=utf-8" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = res.filename || `lich_tieu_duong_${activeProfileKey}.ics`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
    } catch (err) {
      alert(`Không xuất được file lịch .ics: ${err.message}`);
    }
  });

  // Kiểm tra đồng hồ mỗi 20 giây để nhắc đúng giờ
  setInterval(() => {
    const profLabel = profileSelect?.options[profileSelect.selectedIndex]?.text || "Bản thân";
    if (document.getElementById("cpane-schedule")?.classList.contains("active")) {
      renderCalendarTimeline(profLabel);
    }
    if (!remindersEnabled || !lastScheduleRows.length) return;
    const now = new Date();
    const nowMins = now.getHours() * 60 + now.getMinutes();
    const today = getTodayStr();
    const doneSet = getCalDoneSet();

    for (const row of lastScheduleRows) {
      const tStr = row["Khung giờ"] || "07:00";
      const evKey = `${tStr}|${row["Hoạt động"]}`;
      if (doneSet.has(evKey)) continue;
      const diff = timeToMinutes(tStr) - nowMins;
      const fireId = `${today}|${evKey}`;
      if (diff <= 0 && diff >= -2 && !notifiedTodayKeys.has(fireId)) {
        notifiedTodayKeys.add(fireId);
        playGentleChime();
        showDirectNotification(`⏰ ${tStr}: ${row["Hoạt động"]}`, row["Lưu ý"]);
      }
    }
  }, 20000);

  // 4. Giả lập What-If + Lộ trình Dự tính & Xuất Lịch Cá nhân hóa
  const simWeight = document.getElementById("sim-weight");
  const simGlucose = document.getElementById("sim-glucose");
  let lastSimResult = null;
  let lastWeeklyMenuRows = [];

  function renderWeeklyMenu(rows, simRes) {
    const menuBox = document.getElementById("weekly-menu-table");
    const goalBadge = document.getElementById("menu-goal-badge");
    const goalBanner = document.getElementById("menu-goal-banner");
    if (!menuBox || !Array.isArray(rows)) return;

    if (simRes && simRes.roadmap) {
      const rm = simRes.roadmap;
      const sim = simRes.simulated;
      if (goalBadge) goalBadge.textContent = `🎯 Theo mục tiêu ${sim.weight_kg} kg • ${rm.target_kcal} kcal/ngày`;
      if (goalBanner) {
        goalBanner.style.display = "block";
        goalBanner.innerHTML = `<div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;"><span>✅ <strong>Đã áp dụng mục tiêu từ Giả lập What-If:</strong> Dự kiến <strong>${rm.weeks_needed} tuần</strong> đạt <strong>${sim.weight_kg} kg &amp; ${sim.glucose} mg/dL</strong> • Định mức <strong>${rm.target_kcal} kcal/ngày</strong> • ${escapeHtml(rm.carb_rule)}</span><button type="button" class="fb-btn" id="btn-clear-sim-goal">✕ Tắt ràng buộc mục tiêu</button></div>`;
        document.getElementById("btn-clear-sim-goal")?.addEventListener("click", () => {
          lastSimResult = null;
          runAgentMenuGenerator(false);
        });
      }
    } else {
      if (goalBadge) goalBadge.textContent = "Chế độ Low-GI chuẩn";
      if (goalBanner) goalBanner.style.display = "none";
    }

    const hasAct = rows.some((r) => !!r.activity);
    menuBox.innerHTML = `
      <table class="clean-table">
        <thead><tr><th>Ngày</th><th>Bữa sáng</th><th>Bữa trưa</th><th>Bữa tối</th>${hasAct ? "<th>Vận động &amp; Theo dõi</th>" : ""}</tr></thead>
        <tbody>
          ${rows.map((r) => `
            <tr>
              <td><strong>${escapeHtml(r.day)}</strong></td>
              <td>${escapeHtml(r.breakfast)}</td>
              <td>${escapeHtml(r.lunch)}</td>
              <td>${escapeHtml(r.dinner)}</td>
              ${hasAct ? `<td>${escapeHtml(r.activity || "")}</td>` : ""}
            </tr>`).join("")}
        </tbody>
      </table>`;
    if (typeof refreshGroceryList === "function") refreshGroceryList();
  }

  let menuSeed = 1;
  function renderMenuAgentReport(rep) {
    const el = document.getElementById("menu-agent-report");
    if (!el || !rep) return;
    const parts = [
      `🤖 <strong>Agent đã sàng lọc ${rep.total_candidates} món</strong> (${escapeHtml(rep.style_label || "Đa dạng")})`,
    ];
    if (rep.crawled_scanned > 0) parts.push(`Đã quét thêm ${rep.crawled_scanned} món từ Wikipedia`);
    if (rep.filtered_out_count > 0) parts.push(`Đã loại bỏ ${rep.filtered_out_count} món không phù hợp`);
    if (Array.isArray(rep.filter_reasons) && rep.filter_reasons.length) {
      parts.push(`Tiêu chí y khoa: ${escapeHtml(rep.filter_reasons.join(" • "))}`);
    }
    if (Array.isArray(rep.crawled_used) && rep.crawled_used.length) {
      parts.push(`Món mới đưa vào: <em>${escapeHtml(rep.crawled_used.join(", "))}</em>`);
    }
    el.style.display = "block";
    el.innerHTML = parts.join(" | ");
  }

  async function runAgentMenuGenerator(forceCrawl = true) {
    const btn = document.getElementById("btn-generate-menu");
    const style = document.getElementById("menu-style")?.value || "all";
    const exclude = Array.from(document.querySelectorAll("#menu-exclude-box input:checked")).map((c) => c.value);
    menuSeed = (menuSeed % 500) + 1;
    if (btn) {
      btn.disabled = true;
      btn.textContent = "🤖 Agent đang cào & lọc món...";
    }
    try {
      const res = await apiFetch("/api/diabetes/generate-menu", {
        method: "POST",
        body: JSON.stringify({
          patient: collectPatientPayload(),
          style,
          exclude,
          seed: menuSeed,
          diet_tier: lastSimResult?.roadmap?.diet_tier || null,
          walk_mins: lastSimResult?.roadmap?.walk_mins_day || 30,
          force_crawl: forceCrawl,
        }),
      });
      if (Array.isArray(res.menu_rows)) {
        lastWeeklyMenuRows = res.menu_rows;
        renderWeeklyMenu(lastWeeklyMenuRows, lastSimResult);
      }
      renderMenuAgentReport(res.report);
    } catch (err) {
      const el = document.getElementById("menu-agent-report");
      if (el) {
        el.style.display = "block";
        el.textContent = `⚠️ Không tạo được thực đơn mới: ${err.message}`;
      }
    } finally {
      if (btn) {
        btn.disabled = false;
        btn.textContent = "🤖 Agent Cào & Tạo Thực đơn mới";
      }
    }
  }

  document.getElementById("btn-generate-menu")?.addEventListener("click", () => runAgentMenuGenerator(true));
  document.getElementById("menu-style")?.addEventListener("change", () => runAgentMenuGenerator(false));
  document.querySelectorAll("#menu-exclude-box input").forEach((c) => {
    c.addEventListener("change", () => runAgentMenuGenerator(false));
  });

  function downloadCareAndRoadmapTxt() {
    const p = collectPatientPayload();
    const profName = profileSelect?.options[profileSelect.selectedIndex]?.text || "Bản thân";
    const doneHabits = getChecklistChecked();
    const meds = getActiveCustomMeds();
    const rxLines = meds.map((m) => `  - ${m.time} | ${m.name} (${m.dose || "Theo chỉ định"}) — ${m.relation}`).join("\n");
    const schedLines = (lastScheduleRows || []).map((r) => `  - ${r["Khung giờ"]}: ${r["Hoạt động"]} (${r["Lưu ý"]})`).join("\n");
    const menuLines = (lastWeeklyMenuRows || []).map(
      (r) => `  - ${r.day}: Sang [${r.breakfast}] | Trua [${r.lunch}] | Toi [${r.dinner}]` + (r.activity ? ` | ${r.activity}` : "")
    ).join("\n");

    const lines = [
      "====================================================================",
      "KE HOACH LO TRINH MUC TIEU & PHIEU CHAM SOC TIEU DUONG (ADA 2024)",
      "====================================================================",
      `Ho so: ${profName}`,
      `Ngay xuat: ${new Date().toLocaleString("vi-VN")}`,
      "",
      "1. CHI SO SUC KHOE HIEN TAI:",
      `  - Duong huyet (Glucose): ${p.Glucose} mg/dL (${(p.Glucose / 18.018).toFixed(1)} mmol/L)`,
      `  - HbA1c: ${p.HbA1c ?? "Chua nhap"}`,
      `  - Can nang / Chieu cao / BMI: ${p.weight_kg} kg / ${p.height_cm} cm / BMI ${p.BMI}`,
      `  - Huyet ap: ${p.BloodPressure} mmHg | eGFR than: ${p.egfr} mL/phut`,
      "",
    ];

    if (lastSimResult && lastSimResult.roadmap) {
      const b = lastSimResult.baseline;
      const s = lastSimResult.simulated;
      const rm = lastSimResult.roadmap;
      lines.push(
        "2. DU TINH MUC TIEU WHAT-IF & LO TRINH THEO TUAN:",
        `  - Hien tai: ${b.weight_kg} kg | Glucose ${b.glucose} mg/dL | Nguy co ${b.probability_pct}%`,
        `  - Muc tieu: ${s.weight_kg} kg | Glucose ${s.glucose} mg/dL | Nguy co du bao con ${s.probability_pct}%`,
        `  - Thoi gian du kien: ${rm.weeks_needed} tuan`,
        `  - Dinh muc nang luong: ${rm.target_kcal} kcal/ngay (${rm.kcal_note})`,
        `  - Nguyen tac tinh bot: ${rm.carb_rule}`,
        `  - Van dong moi ngay: ${rm.walk_mins_day} phut`,
        "  - Cac moc kiem soat:",
        ...rm.milestones.map((m) => `    * ${m.week_label}: ~${m.expected_weight} kg | ~${m.expected_glucose} mg/dL -> ${m.focus}`),
        ""
      );
    }

    lines.push(
      "3. DON THUOC BAC SI KE:",
      rxLines || `  - Thuoc chinh: ${p.medication || "Chua dung thuoc"}`,
      "",
      "4. LICH 24H HANG NGAY:",
      schedLines || "  (Mo tab Lich 24h de xem chi tiet)",
      "",
      "5. THUC DON 7 NGAY & VAN DONG GOI Y:",
      menuLines || "  (Dang su dung thuc don Low-GI)",
      "",
      "6. THOI QUEN HOM NAY DA HOAN THANH:",
      doneHabits.length ? doneHabits.map((x) => `  [x] ${x}`).join("\n") : "  (Chua danh dau muc nao)",
      "====================================================================",
    );

    const blob = new Blob([lines.join("\n")], { type: "text/plain;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `lo_trinh_cham_soc_${activeProfileKey}.txt`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
  }

  async function exportGoalCalendarIcs() {
    const profLabel = profileSelect?.options[profileSelect.selectedIndex]?.text || "Bản thân";
    const targetGlu = (lastSimResult?.simulated?.glucose) || parseFloat(inpGlucose.value) || 145;
    try {
      const res = await apiFetch("/api/diabetes/calendar-ics", {
        method: "POST",
        body: JSON.stringify({
          medication: inpMed.value,
          glucose: targetGlu,
          custom_meds: getActiveCustomMeds(),
          profile_label: profLabel,
        }),
      });
      const blob = new Blob([res.ics_content], { type: "text/calendar;charset=utf-8" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `lich_lo_trinh_${activeProfileKey}.ics`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
    } catch (err) {
      alert(`Không xuất được file lịch .ics: ${err.message}`);
    }
  }

  simWeight?.addEventListener("input", () => {
    document.getElementById("val-sim-weight").textContent = `${simWeight.value} kg`;
  });
  simGlucose?.addEventListener("input", () => {
    document.getElementById("val-sim-glucose").textContent = `${simGlucose.value} mg/dL`;
  });

  async function runSimulation() {
    const btn = document.getElementById("btn-run-sim");
    const box = document.getElementById("sim-result-box");
    btn.disabled = true;
    btn.textContent = "Đang chạy mô hình AI & Lập lộ trình...";
    try {
      const res = await apiFetch("/api/diabetes/simulate", {
        method: "POST",
        body: JSON.stringify({
          patient: collectPatientPayload(),
          target_weight_kg: parseFloat(simWeight.value) || 62,
          target_glucose: parseFloat(simGlucose.value) || 115,
          target_hba1c: parseFloat(document.getElementById("sim-hba1c").value) || 6.5,
        }),
      });
      lastSimResult = res;
      const b = res.baseline;
      const s = res.simulated;
      const dProb = res.delta_prob_pct;
      const dComp = res.delta_comp_score;
      const rm = res.roadmap || null;

      if (rm && Array.isArray(rm.tailored_menu)) {
        lastWeeklyMenuRows = rm.tailored_menu;
        renderWeeklyMenu(lastWeeklyMenuRows, res);
      }

      const roadmapHtml = rm ? `
        <div class="roadmap-box">
          <div class="roadmap-head">🗺️ Lộ trình Dự tính Đạt mục tiêu (${rm.weeks_needed} tuần)</div>
          <div class="roadmap-kpis">
            <div class="log-kpi"><span>Thời gian</span><strong>${rm.weeks_needed} tuần</strong></div>
            <div class="log-kpi"><span>Định mức</span><strong>${rm.target_kcal} kcal</strong></div>
            <div class="log-kpi"><span>Đi bộ/ngày</span><strong>${rm.walk_mins_day} phút</strong></div>
          </div>
          <div class="roadmap-rule">🍚 ${escapeHtml(rm.carb_rule)}</div>
          <div class="roadmap-milestones">
            ${(rm.milestones || []).map((m) => `
              <div class="rm-step">
                <strong>${escapeHtml(m.week_label)}</strong>
                <span>~${m.expected_weight} kg • ~${m.expected_glucose} mg/dL</span>
                <small>${escapeHtml(m.focus)}</small>
              </div>
            `).join("")}
          </div>
          <div class="roadmap-actions">
            <button type="button" class="btn btn-primary btn-sm" id="btn-sim-to-menu">🗓️ Xem Thực đơn 7 ngày đã lập</button>
            <button type="button" class="btn btn-ghost btn-sm" id="btn-sim-dl-txt">📄 Tải Lịch Lộ trình (.txt)</button>
            <button type="button" class="btn btn-ghost btn-sm" id="btn-sim-dl-ics">📅 Xuất Google Calendar (.ics)</button>
          </div>
        </div>
      ` : "";

      box.innerHTML = `
        <div class="sim-compare-grid">
          <div class="sim-col">
            <span class="st-label">Hiện tại</span>
            <div><strong>${b.probability_pct}%</strong> (${escapeHtml(b.risk_tier)})</div>
            <div style="font-size:0.8rem;color:#475569;margin-top:4px;">Cân nặng ${b.weight_kg} kg • BMI ${b.bmi} • Glucose ${b.glucose} • Biến chứng ${b.complication_risk_score}/100</div>
          </div>
          <div class="sim-col after">
            <span class="st-label">Khi đạt mục tiêu</span>
            <div><strong>${s.probability_pct}%</strong> (${escapeHtml(s.risk_tier)})</div>
            <div style="font-size:0.8rem;color:#0369a1;margin-top:4px;">Cân nặng ${s.weight_kg} kg • BMI ${s.bmi} • Glucose ${s.glucose} • Biến chứng ${s.complication_risk_score}/100</div>
          </div>
        </div>
        <div class="sim-delta">
          🎯 Thay đổi dự báo: Nguy cơ tiểu đường <strong>${dProb > 0 ? "+" : ""}${dProb}%</strong> | Điểm biến chứng <strong>${dComp > 0 ? "+" : ""}${dComp} điểm</strong>
        </div>
        ${roadmapHtml}`;

      document.getElementById("btn-sim-to-menu")?.addEventListener("click", () => {
        document.querySelector('#care-tabs .care-tab[data-ctab="plan"]')?.click();
      });
      document.getElementById("btn-sim-dl-txt")?.addEventListener("click", downloadCareAndRoadmapTxt);
      document.getElementById("btn-sim-dl-ics")?.addEventListener("click", exportGoalCalendarIcs);
    } catch (err) {
      box.innerHTML = `<p class="sub-note">Lỗi giả lập: ${escapeHtml(err.message)}</p>`;
    } finally {
      btn.disabled = false;
      btn.textContent = "🔮 Chạy Giả lập Mô hình AI";
    }
    return lastSimResult;
  }
  document.getElementById("btn-run-sim")?.addEventListener("click", runSimulation);

  // 5. Checklist + Tải Phiếu Tóm tắt & Lộ trình (.txt / .ics)
  document.querySelectorAll("#daily-checklist input").forEach((chk) => {
    chk.addEventListener("change", () => {
      updateChecklistUI();
      saveCurrentProfileState();
    });
  });

  document.getElementById("btn-download-sheet")?.addEventListener("click", downloadCareAndRoadmapTxt);
  document.getElementById("btn-plan-export-ics")?.addEventListener("click", exportGoalCalendarIcs);

  // 2B. BỘ GHÉP MÂM CƠM 1 BỮA
  let mealPlateItems = [
    { name: "Cơm trắng", portion: 0.5 },
    { name: "Thịt rang", portion: 1.0 },
    { name: "Rau muống luộc", portion: 1.0 },
  ];

  async function renderMealPlate() {
    const chipsBox = document.getElementById("meal-plate-chips");
    const sumBox = document.getElementById("meal-plate-summary");
    if (!chipsBox || !sumBox) return;

    chipsBox.innerHTML = mealPlateItems.length
      ? mealPlateItems.map((it, i) => `
          <span class="meal-chip">
            ${escapeHtml(formatDishTitle(it.name))} (${it.portion} phần)
            <button type="button" class="fb-btn meal-del" data-idx="${i}" style="padding:1px 6px;">✕</button>
          </span>
        `).join("")
      : `<span class="sub-note">Chưa có món nào trong mâm cơm.</span>`;

    chipsBox.querySelectorAll(".meal-del").forEach((b) => {
      b.addEventListener("click", () => {
        mealPlateItems.splice(parseInt(b.dataset.idx, 10), 1);
        renderMealPlate();
      });
    });

    if (!mealPlateItems.length) {
      sumBox.innerHTML = "";
      return;
    }

    sumBox.innerHTML = `<p class="sub-note">🤖 Đang tính tổng tải đường cả mâm cơm...</p>`;
    try {
      const res = await apiFetch("/api/diabetes/meal-plan", {
        method: "POST",
        body: JSON.stringify({
          items: mealPlateItems,
          glucose: parseFloat(inpGlucose.value) || 145,
        }),
      });
      sumBox.innerHTML = `
        <div class="food-metrics" style="margin-bottom:8px;">
          <div class="log-kpi"><span>Tổng Năng lượng</span><strong>${res.total_kcal} kcal</strong></div>
          <div class="log-kpi"><span>Tổng Tinh bột</span><strong>${res.total_carb_g}g Carb</strong></div>
          <div class="log-kpi"><span>Tải đường GL • Đi bộ</span><strong>GL ${res.total_gl} • ${res.walk_mins}p</strong></div>
        </div>
        <div class="info-chip ${res.status.includes("🟢") ? "chip-green" : res.status.includes("🟡") ? "chip-amber" : "chip-red"}" style="text-align:left;margin-bottom:6px;">
          <strong>${escapeHtml(res.status)}</strong>
        </div>
        <p class="food-tip-line">💡 ${formatInline(res.advice)}</p>
      `;
    } catch (err) {
      sumBox.innerHTML = `<p class="sub-note">⚠️ Lỗi tính mâm cơm: ${escapeHtml(err.message)}</p>`;
    }
  }

  document.getElementById("btn-meal-add")?.addEventListener("click", () => {
    const nEl = document.getElementById("meal-item-name");
    const pEl = document.getElementById("meal-item-portion");
    const name = (nEl?.value || "").trim();
    if (!name) return;
    mealPlateItems.push({ name, portion: parseFloat(pEl?.value || "1") || 1.0 });
    if (nEl) nEl.value = "";
    renderMealPlate();
  });
  document.getElementById("meal-item-name")?.addEventListener("keydown", (e) => {
    if (e.key === "Enter") { e.preventDefault(); document.getElementById("btn-meal-add")?.click(); }
  });
  document.getElementById("btn-meal-clear")?.addEventListener("click", () => {
    mealPlateItems = [];
    renderMealPlate();
  });
  document.querySelectorAll(".meal-preset").forEach((b) => {
    b.addEventListener("click", () => {
      mealPlateItems = [
        { name: "Cơm trắng", portion: 0.5 },
        { name: "Thịt rang", portion: 1.0 },
        { name: "Rau muống luộc", portion: 1.0 },
      ];
      renderMealPlate();
    });
  });

  // 5B. DANH SÁCH ĐI CHỢ TỰ ĐỘNG TỪ THỰC ĐƠN 7 NGÀY
  async function refreshGroceryList() {
    const grid = document.getElementById("grocery-list-grid");
    if (!grid) return;
    try {
      const res = await apiFetch("/api/diabetes/grocery-list", {
        method: "POST",
        body: JSON.stringify({ menu_rows: lastWeeklyMenuRows || [] }),
      });
      const g = res.groups || {};
      const cols = [
        { title: "🥩 Thịt, Cá, Trứng & Đậu", items: g.protein || [] },
        { title: "🥬 Rau củ GI thấp & Quả", items: g.veggies || [] },
        { title: "🍚 Tinh bột chậm & Sữa", items: g.carbs_dairy || [] },
      ];
      const boughtSet = new Set(profileStore[activeProfileKey]?.boughtGroceries || []);
      grid.innerHTML = cols.map((col) => `
        <div class="grocery-col">
          <h4>${escapeHtml(col.title)}</h4>
          <div class="grocery-items">
            ${col.items.map((item) => `
              <label class="grocery-item">
                <input type="checkbox" class="groc-chk" value="${escapeHtml(item)}" ${boughtSet.has(item) ? "checked" : ""} />
                <span>${escapeHtml(item)}</span>
              </label>
            `).join("")}
          </div>
        </div>
      `).join("");

      grid.querySelectorAll(".groc-chk").forEach((c) => {
        c.addEventListener("change", () => {
          const checked = Array.from(grid.querySelectorAll(".groc-chk:checked")).map((x) => x.value);
          profileStore[activeProfileKey].boughtGroceries = checked;
          saveCurrentProfileState();
        });
      });
    } catch (_e) {}
  }
  document.getElementById("btn-refresh-grocery")?.addEventListener("click", refreshGroceryList);

  // 6. THEO DÕI CHU KỲ XÉT NGHIỆM & TÁI KHÁM
  const DEFAULT_CHECKUPS = [
    { id: "hba1c", name: "Xét nghiệm HbA1c định kỳ", cycleDays: 90, note: "Đánh giá đường huyết trung bình 3 tháng qua (mục tiêu < 7.0%)." },
    { id: "renal", name: "Xét nghiệm Thận (eGFR & Vi đạm niệu)", cycleDays: 180, note: "Kiểm tra chức năng lọc cầu thận & an toàn liều Metformin." },
    { id: "lipid", name: "Xét nghiệm Mỡ máu (Lipid toàn phần)", cycleDays: 180, note: "Theo dõi LDL-Cholesterol, Triglyceride phòng biến chứng mạch máu." },
    { id: "eye", name: "Khám Đáy mắt / Võng mạc", cycleDays: 365, note: "Tầm soát sớm biến chứng võng mạc đái tháo đường." },
    { id: "rx_visit", name: "Tái khám Nội tiết & Lĩnh thuốc", cycleDays: 30, note: "Mang theo Sổ tay đường huyết & Phiếu chăm sóc để bác sĩ điều chỉnh đơn." },
  ];

  function offsetDaysStr(daysAgo) {
    const d = new Date(Date.now() - daysAgo * 86400000);
    return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
  }

  function addDaysToYmd(ymdStr, addDays) {
    const parts = String(ymdStr || "").split("-").map((x) => parseInt(x, 10));
    if (parts.length !== 3 || parts.some(isNaN)) return "";
    const dt = new Date(parts[0], parts[1] - 1, parts[2] + addDays);
    return `${dt.getFullYear()}-${String(dt.getMonth() + 1).padStart(2, "0")}-${String(dt.getDate()).padStart(2, "0")}`;
  }

  function getComputedCheckups() {
    const saved = profileStore[activeProfileKey]?.checkupDates || {};
    const defaultLast = {
      hba1c: offsetDaysStr(72),
      renal: offsetDaysStr(150),
      lipid: offsetDaysStr(120),
      eye: offsetDaysStr(290),
      rx_visit: offsetDaysStr(22),
    };
    const todayMs = new Date(getTodayStr() + "T00:00:00").getTime();

    return DEFAULT_CHECKUPS.map((c) => {
      const lastDate = saved[c.id] || defaultLast[c.id];
      const nextDate = addDaysToYmd(lastDate, c.cycleDays);
      const nextMs = nextDate ? new Date(nextDate + "T00:00:00").getTime() : todayMs;
      const daysLeft = Math.round((nextMs - todayMs) / 86400000);
      return { ...c, lastDate, nextDate, daysLeft };
    });
  }

  function renderCheckups() {
    const grid = document.getElementById("checkups-grid");
    if (!grid) return;
    const profLabel = profileSelect?.options[profileSelect.selectedIndex]?.text || "Bản thân";
    const items = getComputedCheckups();

    grid.innerHTML = items.map((c) => {
      const cls = c.daysLeft < 0 ? "overdue" : c.daysLeft <= 14 ? "due-soon" : "";
      const badge = c.daysLeft < 0
        ? `🚨 Quá hạn ${Math.abs(c.daysLeft)} ngày!`
        : c.daysLeft === 0
        ? `🔔 Đến hạn hôm nay!`
        : c.daysLeft <= 14
        ? `⏳ Còn ${c.daysLeft} ngày (Sắp tới hạn)`
        : `✅ Còn ${c.daysLeft} ngày`;

      const ymdCompact = c.nextDate.replace(/-/g, "");
      const gcalUrl = `https://calendar.google.com/calendar/render?` + new URLSearchParams({
        action: "TEMPLATE",
        text: `${c.name} [${profLabel}]`,
        dates: `${ymdCompact}T080000/${ymdCompact}T090000`,
        details: c.note,
      }).toString();

      return `
        <div class="checkup-card ${cls}">
          <h4>${escapeHtml(c.name)}</h4>
          <div class="checkup-meta">Chu kỳ khuyến nghị: <strong>${c.cycleDays} ngày</strong></div>
          <div class="field-group" style="margin-bottom:4px;">
            <label style="font-size:0.74rem;">Ngày khám / xét nghiệm gần nhất:</label>
            <input type="date" class="text-input chk-last-date" data-cid="${escapeHtml(c.id)}" value="${escapeHtml(c.lastDate)}" />
          </div>
          <div class="checkup-meta">📅 Hẹn tiếp theo: <strong>${escapeHtml(c.nextDate)}</strong></div>
          <div class="info-chip ${c.daysLeft < 0 ? "chip-red" : c.daysLeft <= 14 ? "chip-amber" : "chip-green"}" style="margin-bottom:4px;">
            ${escapeHtml(badge)}
          </div>
          <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;flex-wrap:wrap;">
            <small class="sub-note" style="margin:0;flex:1;">${escapeHtml(c.note)}</small>
            <a class="gcal-link-btn" href="${escapeHtml(gcalUrl)}" target="_blank" rel="noopener noreferrer">📅 + Google</a>
          </div>
        </div>
      `;
    }).join("");

    grid.querySelectorAll(".chk-last-date").forEach((inp) => {
      inp.addEventListener("change", () => {
        const cid = inp.dataset.cid;
        if (!profileStore[activeProfileKey].checkupDates) {
          profileStore[activeProfileKey].checkupDates = {};
        }
        profileStore[activeProfileKey].checkupDates[cid] = inp.value;
        saveCurrentProfileState();
        renderCheckups();
      });
    });
  }

  document.getElementById("btn-export-checkup-ics")?.addEventListener("click", async () => {
    const profLabel = profileSelect?.options[profileSelect.selectedIndex]?.text || "Bản thân";
    const items = getComputedCheckups();
    try {
      const res = await apiFetch("/api/diabetes/checkup-ics", {
        method: "POST",
        body: JSON.stringify({
          checkups: items.map((c) => ({ name: c.name, next_date: c.nextDate, note: c.note })),
          profile_label: profLabel,
        }),
      });
      const blob = new Blob([res.ics_content], { type: "text/calendar;charset=utf-8" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = res.filename || "lich_tai_kham.ics";
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
    } catch (err) {
      alert(`Không xuất được lịch tái khám: ${err.message}`);
    }
  });

  // Khởi tạo hồ sơ & công cụ ngay khi mở trang
  loadProfileIntoUI("self");
  loadDiabetesToolsMeta();
  renderMealPlate();

  // =========================================================================
  // TAB 2: DỰ ĐOÁN GIÁ NHÀ VIỆT NAM
  // =========================================================================
  async function runHousingPredict() {
    const btn = document.getElementById("btn-housing-predict");
    btn.disabled = true;
    btn.textContent = "Đang định giá...";
    try {
      const payload = {
        area: parseFloat(document.getElementById("h-area").value) || 75,
        frontage: parseFloat(document.getElementById("h-frontage").value) || 5,
        access_road: parseFloat(document.getElementById("h-road").value) || 5,
        floors: parseFloat(document.getElementById("h-floors").value) || 3,
        bedrooms: parseFloat(document.getElementById("h-bed").value) || 3,
        bathrooms: parseFloat(document.getElementById("h-bath").value) || 2,
        house_direction: document.getElementById("h-dir").value,
        balcony_direction: document.getElementById("h-balcony").value,
        legal_status: document.getElementById("h-legal").value,
        furniture_state: document.getElementById("h-furn").value,
      };
      const res = await apiFetch("/api/housing/predict", {
        method: "POST",
        body: JSON.stringify(payload),
      });
      document.getElementById("h-res-price").textContent = `${res.predicted_price_ty} Tỷ`;
      document.getElementById("h-res-unit").textContent = `${res.unit_price_trieu_m2} Triệu/m²`;
      document.getElementById("h-res-segment").textContent = res.segment;
      document.getElementById("h-res-range").textContent = `${res.price_range_low_ty} – ${res.price_range_high_ty} Tỷ VNĐ`;
      const fillPct = Math.min(100, Math.max(8, (res.predicted_price_ty / 20.0) * 100));
      document.getElementById("h-range-fill").style.width = `${fillPct.toFixed(0)}%`;
      document.getElementById("h-res-highlights").innerHTML = (res.highlights || [])
        .map((x) => `<li>${escapeHtml(x)}</li>`)
        .join("");
    } catch (err) {
      document.getElementById("h-res-highlights").innerHTML = `<li>⚠️ Lỗi định giá: ${escapeHtml(err.message)}</li>`;
    } finally {
      btn.disabled = false;
      btn.textContent = "💰 Định giá Bất động sản Ngay";
    }
  }

  document.getElementById("btn-housing-predict").addEventListener("click", runHousingPredict);
  document.querySelectorAll(".housing-preset").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.getElementById("h-area").value = btn.dataset.area;
      document.getElementById("h-frontage").value = btn.dataset.frontage;
      document.getElementById("h-road").value = btn.dataset.road;
      document.getElementById("h-floors").value = btn.dataset.floors;
      document.getElementById("h-bed").value = btn.dataset.bed;
      document.getElementById("h-bath").value = btn.dataset.bath;
      document.getElementById("h-dir").value = btn.dataset.dir;
      document.getElementById("h-legal").value = btn.dataset.legal;
      document.getElementById("h-furn").value = btn.dataset.furn;
      runHousingPredict();
    });
  });

  // =========================================================================
  // TAB 3: THỊ TRƯỜNG CHỨNG KHOÁN & VÀNG
  // =========================================================================
  async function loadMarketOverview() {
    try {
      const data = await apiFetch("/api/market/overview");
      const quotes = data.quotes || {};
      const sBox = document.getElementById("market-stock-list");
      const gBox = document.getElementById("market-gold-list");

      const fmtPriceBadge = (sym, isVnd = true) => {
        const q = quotes[sym];
        if (!q) return "";
        const cls = q.trend_5d_pct >= 0 ? "mkt-up" : "mkt-down";
        const valStr = isVnd ? `${Number(q.price).toLocaleString("vi-VN")}đ` : `$${Number(q.price).toLocaleString("en-US")}/oz`;
        const sign = q.trend_5d_pct >= 0 ? "+" : "";
        return `<span class="mkt-price-pill ${cls}">${valStr} (${sign}${q.trend_5d_pct}%)</span>`;
      };

      sBox.innerHTML = (data.stocks || []).map((s) => {
        const symKey = `${s.Ma_CP}.VN`;
        return `
        <div class="mkt-item" data-cat="stock" data-q="Phân tích chi tiết cổ phiếu ${escapeHtml(s.Ma_CP)} (${escapeHtml(s.Dong_Luc)})">
          <div class="mkt-title">
            <span>${escapeHtml(s.Ma_CP)} • ${escapeHtml(s.San)}</span>
            ${fmtPriceBadge(symKey, true)}
          </div>
          <div class="mkt-meta">ROE ${escapeHtml(s.ROE)} • P/E ${escapeHtml(s.PE)} — ${escapeHtml(s.Dong_Luc)}</div>
        </div>
      `;
      }).join("");

      gBox.innerHTML = (data.gold || []).map((g) => {
        const badge = g.Loai_Vang.includes("XAU") ? fmtPriceBadge("GC=F", false) : "";
        return `
        <div class="mkt-item" data-cat="gold" data-q="Phân tích yếu tố chi phối ${escapeHtml(g.Loai_Vang)}: ${escapeHtml(g.Yeu_To_Chi_Phoi_1)}">
          <div class="mkt-title">
            <span>${escapeHtml(g.Loai_Vang)}</span>
            ${badge}
          </div>
          <div class="mkt-meta">${escapeHtml(g.Yeu_To_Chi_Phoi_1)} • ${escapeHtml(g.Yeu_To_Chi_Phoi_2)}</div>
        </div>
      `;
      }).join("");

      if (quotes["FPT.VN"]) document.getElementById("chip-fpt").textContent = `💻 FPT: ${Number(quotes["FPT.VN"].price).toLocaleString("vi-VN")}đ`;
      if (quotes["HPG.VN"]) document.getElementById("chip-hpg").textContent = `🏗️ HPG: ${Number(quotes["HPG.VN"].price).toLocaleString("vi-VN")}đ`;
      if (quotes["VCB.VN"]) document.getElementById("chip-vcb").textContent = `🏦 VCB: ${Number(quotes["VCB.VN"].price).toLocaleString("vi-VN")}đ`;
      if (quotes["GC=F"]) document.getElementById("chip-xau").textContent = `🪙 Vàng XAU: $${Number(quotes["GC=F"].price).toLocaleString("en-US")}/oz (${quotes["GC=F"].trend_5d_pct >= 0 ? "+" : ""}${quotes["GC=F"].trend_5d_pct}%)`;

      document.querySelectorAll(".mkt-item").forEach((card) => {
        card.addEventListener("click", () => sendMarketQuery(card.dataset.q, card.dataset.cat));
      });
    } catch (err) {
      document.getElementById("market-stock-list").textContent = "Không tải được bảng thị trường.";
    }
  }

  const mktMessages = document.getElementById("market-chat-messages");
  const mktInput = document.getElementById("market-chat-input");
  const mktSend = document.getElementById("btn-market-send");

  async function sendMarketQuery(queryText, category = "all") {
    const q = queryText.trim();
    if (!q) return;
    const uDiv = document.createElement("div");
    uDiv.className = "msg msg-user";
    uDiv.innerHTML = `<div class="msg-avatar">🧑</div><div class="msg-bubble"><p>${escapeHtml(q)}</p></div>`;
    mktMessages.appendChild(uDiv);
    mktMessages.scrollTop = mktMessages.scrollHeight;
    mktInput.value = "";
    mktSend.disabled = true;
    mktSend.textContent = "Đang tra cứu...";
    try {
      const res = await apiFetch("/api/market/ask", {
        method: "POST",
        body: JSON.stringify({ query: q, category }),
      });
      const bDiv = document.createElement("div");
      bDiv.className = "msg msg-bot";
      bDiv.innerHTML = `<div class="msg-avatar">💹</div><div class="msg-bubble">${formatMarkdown(res.answer)}</div>`;
      mktMessages.appendChild(bDiv);
      mktMessages.scrollTop = mktMessages.scrollHeight;
      return res.answer || "";
    } catch (err) {
      const eDiv = document.createElement("div");
      eDiv.className = "msg msg-bot";
      eDiv.innerHTML = `<div class="msg-avatar">⚠️</div><div class="msg-bubble"><p>${escapeHtml(err.message)}</p></div>`;
      mktMessages.appendChild(eDiv);
      return "";
    } finally {
      mktSend.disabled = false;
      mktSend.textContent = "Phân tích ➤";
    }
  }

  document.getElementById("market-chat-form").addEventListener("submit", (e) => {
    e.preventDefault();
    sendMarketQuery(mktInput.value);
  });
  document.querySelectorAll(".market-qbtn").forEach((btn) => {
    btn.addEventListener("click", () => sendMarketQuery(btn.dataset.q, btn.dataset.cat || "all"));
  });
  document.getElementById("btn-market-clear").addEventListener("click", () => {
    mktMessages.innerHTML = "";
  });

  // =========================================================================
  // TAB 4: DỰ ĐOÁN RỜI MẠNG TELCO
  // =========================================================================
  async function runTelcoPredict() {
    const btn = document.getElementById("btn-telco-predict");
    btn.disabled = true;
    btn.textContent = "Đang đánh giá...";
    try {
      const payload = {
        tenure: parseFloat(document.getElementById("t-tenure").value) || 0,
        MonthlyCharges: parseFloat(document.getElementById("t-charge").value) || 70,
        Contract: document.getElementById("t-contract").value,
        InternetService: document.getElementById("t-internet").value,
        PaymentMethod: document.getElementById("t-pay").value,
        OnlineSecurity: document.getElementById("t-sec").value,
        TechSupport: document.getElementById("t-tech").value,
      };
      const res = await apiFetch("/api/telco/predict", {
        method: "POST",
        body: JSON.stringify(payload),
      });
      const prob = Number(res.churn_probability_pct) || 0;
      document.getElementById("t-res-prob").textContent = `${prob}%`;
      document.getElementById("t-res-tier").textContent = res.risk_tier;
      const stroke = prob >= 55 ? "#fda4af" : prob >= 30 ? "#fde047" : "#6ee7b7";
      setGauge("telco-gauge-arc", prob, stroke);
      document.getElementById("t-res-action").textContent = res.recommended_action;
      document.getElementById("t-res-factors").innerHTML = (res.factors || [])
        .map((x) => `<li>${escapeHtml(x)}</li>`)
        .join("");
    } catch (err) {
      document.getElementById("t-res-action").textContent = `Lỗi: ${err.message}`;
    } finally {
      btn.disabled = false;
      btn.textContent = "📡 Đánh giá Nguy cơ Rời mạng";
    }
  }

  document.getElementById("btn-telco-predict").addEventListener("click", runTelcoPredict);
  document.querySelectorAll(".telco-preset").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.getElementById("t-tenure").value = btn.dataset.tenure;
      document.getElementById("t-contract").value = btn.dataset.contract;
      document.getElementById("t-internet").value = btn.dataset.net;
      document.getElementById("t-pay").value = btn.dataset.pay;
      document.getElementById("t-charge").value = btn.dataset.charge;
      document.getElementById("t-sec").value = btn.dataset.sec;
      document.getElementById("t-tech").value = btn.dataset.tech;
      runTelcoPredict();
    });
  });
})();
