(function () {
  "use strict";
  const Engine = globalThis.ColorEngine;
  const presets = globalThis.ColorStudioPresets;
  if (!Engine || !Array.isArray(presets) || !presets.length) {
    const banner = document.getElementById("boot-error");
    const detail = document.getElementById("boot-error-detail");
    if (detail) detail.textContent = "Không tìm thấy thư viện phối màu. Giữ nguyên presets.js, color-engine.js và studio.js cùng thư mục với index.html, sau đó tải lại trang.";
    if (banner) banner.hidden = false;
    document.body.classList.add("boot-failed");
    const shell = document.querySelector(".app-shell");
    if (shell) shell.inert = true;
    return;
  }
  const $ = id => document.getElementById(id);
  const has = o => o && typeof o === "object" && !Array.isArray(o);
  const roleDescriptions = {
    background:"Nền trang", surface:"Nền card", surfaceSubtle:"Mặt màu nhẹ",
    textPrimary:"Chữ chính", textSecondary:"Chữ phụ",
    action:"Nút chính", actionHover:"Nút khi hover", onAction:"Chữ trên nút",
    focus:"Vòng focus", borderStrong:"Viền quan trọng",
    accent:"Nhấn pastel 1", onAccent:"Chữ trên nhấn 1",
    accentAlt:"Nhấn pastel 2", onAccentAlt:"Chữ trên nhấn 2",
    chartRunning:"Biểu đồ running", chartCycling:"Biểu đồ cycling",
    chartWalking:"Biểu đồ walking", success:"Thành công",
    onSuccess:"Chữ thành công", error:"Lỗi", onError:"Chữ lỗi"
  };
  const kindLabels = {
    background:"CANVAS", surface:"SURFACE", surfaceSubtle:"TINTED", action:"PRIMARY",
    accent:"ACCENT 1", accentAlt:"ACCENT 2"
  };
  const state = {
    presetId:presets[0].id, roles:{ ...presets[0].roles }, selected:"action",
    settings:{ hue:260, saturation:65, brightness:43, pastel:80, harmony:"split", theme:"light" },
    overrides:{}, locked:new Set(), manuallyChanged:false,
    mixA:"action", mixB:"accent", mixPercent:50, mixMethod:"oklab",
    view:"dashboard", lastToast:0
  };
  const undoHistory = [];
  let toastTimer = null;
  const motionTiming = Object.freeze({
    panel: {duration:300,easing:"cubic-bezier(0.22,1,0.36,1)"},
    accordion: {duration:340,easing:"cubic-bezier(0.22,1,0.36,1)"},
    feedback: {duration:240,easing:"cubic-bezier(0.22,1,0.36,1)"}
  });
  const reduceMotion = () => window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  let lastRenderedView = null;
  let viewAnimation = null;
  let previewHeightAnimation = null;
  let advancedAnimation = null;
  let advancedTargetOpen = true;
  function motion(element,frames,timing) {
    if(reduceMotion() || !element || typeof element.animate !== "function") return null;
    return element.animate(frames,timing);
  }
  function advanceAnimation(open,animated=true) {
    const details=$("advanced-controls"), body=details.querySelector(".advanced-inner");
    const from=details.open ? body.getBoundingClientRect().height : 0;
    advancedTargetOpen=open;
    if(advancedAnimation) {
      advancedAnimation.cancel();
      advancedAnimation=null;
    }
    if(!animated || reduceMotion() || !window.matchMedia("(max-width:740px)").matches) {
      details.open=open;
      body.style.removeProperty("overflow");
      return;
    }
    if(open) details.open=true;
    const to=open ? body.scrollHeight : 0;
    if(Math.abs(from-to)<1) {
      details.open=open;
      body.style.removeProperty("overflow");
      return;
    }
    body.style.overflow="hidden";
    const animation=motion(body,[
      {height:from+"px",opacity:from===0?0:1},
      {height:to+"px",opacity:open?1:0}
    ],{...motionTiming.accordion,fill:"none"});
    advancedAnimation=animation;
    animation.onfinish=()=>{
      if(advancedAnimation!==animation)return;
      if(!open)details.open=false;
      body.style.removeProperty("overflow");
      advancedAnimation=null;
    };
  }
  function updateTabIndicator() {
    const track=document.querySelector(".preview-switch");
    const active=$("tab-"+state.view);
    if(!track || !active)return;
    track.style.setProperty("--tab-offset",active.offsetLeft+"px");
    track.style.setProperty("--tab-width",active.offsetWidth+"px");
    track.classList.add("motion-positioned");
  }
  const days = ["Thứ Hai","Thứ Ba","Thứ Tư","Thứ Năm","Thứ Sáu","Thứ Bảy","Chủ Nhật"];
  const demoPeriods = {
    current:{ name:"Tuần này", entries:[
      ["running",6.1],["muted",0.9],["running",9.3],["cycling",11.0],
      ["walking",4.6],["running",7.1],["walking",3.6]
    ]},
    previous:{ name:"Tuần trước", entries:[
      ["running",4.2],["walking",2.0],["cycling",6.8],["cycling",8.1],
      ["walking",4.1],["running",5.7],["running",5.1]
    ]}
  };

  function toast(message) {
    $("toast").textContent = message;
    $("toast").classList.add("visible");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => $("toast").classList.remove("visible"), 2600);
  }
  function remember() {
    undoHistory.push(JSON.stringify({
      presetId:state.presetId, roles:state.roles, settings:state.settings,
      overrides:state.overrides, selected:state.selected,
      locked:[...state.locked], manuallyChanged:state.manuallyChanged
    }));
    if (undoHistory.length>35) undoHistory.shift();
    $("undo-btn").disabled = false;
  }
  function undo() {
    if (!undoHistory.length) return;
    const last = JSON.parse(undoHistory.pop());
    Object.assign(state,{
      presetId:last.presetId,roles:last.roles,settings:last.settings,
      overrides:last.overrides,selected:last.selected,
      locked:new Set(last.locked),manuallyChanged:last.manuallyChanged
    });
    $("undo-btn").disabled = !undoHistory.length;
    clearHexError();
    render();
    toast("Đã hoàn tác thay đổi màu.");
  }
  function clearHexError() {
    $("hex-error").hidden = true;
    $("hex-error").textContent = "";
    $("selected-hex-input").removeAttribute("aria-invalid");
    $("selected-hex-input").removeAttribute("aria-describedby");
  }
  function showHexError(message) {
    $("hex-error").hidden = false;
    $("hex-error").textContent = message;
    $("selected-hex-input").setAttribute("aria-invalid","true");
    $("selected-hex-input").setAttribute("aria-describedby","hex-error");
  }
  function storageSave() {
    try {
      localStorage.setItem("aco-color-studio-v1", JSON.stringify({
        presetId:state.presetId, roles:state.roles, settings:state.settings,
        overrides:state.overrides, locked:[...state.locked], selected:state.selected,
        mixA:state.mixA, mixB:state.mixB, mixPercent:state.mixPercent,
        mixMethod:state.mixMethod, view:state.view
      }));
      $("sync-status").textContent = "Đã lưu trên trình duyệt";
    } catch (_) {
      $("sync-status").textContent = "Chưa thể lưu tự động — dùng Xuất JSON";
    }
  }
  function storageRestore() {
    try {
      const last = JSON.parse(localStorage.getItem("aco-color-studio-v1") || "null");
      if (!has(last) || !presets.some(p => p.id === last.presetId)) return;
      if (!has(last.roles) || Object.keys(roleDescriptions).some(r => {
        try { Engine.normalizeHex(last.roles[r]); return false; } catch (_) { return true; }
      })) return;
      if (!has(last.settings) || !Engine.harmonyOffsets[last.settings.harmony]) return;
      state.presetId = last.presetId;
      state.roles = { ...last.roles };
      state.settings = { ...state.settings, ...last.settings };
      state.overrides = has(last.overrides) ? last.overrides : {};
      state.locked = new Set((last.locked || []).filter(r => roleDescriptions[r]));
      state.selected = roleDescriptions[last.selected] ? last.selected : "action";
      state.mixA = roleDescriptions[last.mixA] ? last.mixA : "action";
      state.mixB = roleDescriptions[last.mixB] ? last.mixB : "accent";
      state.mixPercent = Engine.clamp(last.mixPercent,0,100);
      state.mixMethod = ["oklab","srgb"].includes(last.mixMethod) ? last.mixMethod : "oklab";
      state.view = ["dashboard","components","gradient"].includes(last.view) ? last.view : "dashboard";
      state.manuallyChanged = true;
    } catch (_) { /* malformed local state must never block the design tool */ }
  }
  function sourcePreset() {
    return presets.find(p => p.id === state.presetId) || presets[0];
  }
  function loadPreset(id) {
    const preset = presets.find(p => p.id === id);
    if (!preset) throw new Error("Unknown preset: " + id);
    remember();
    state.presetId = id;
    state.roles = { ...preset.roles };
    const [h,s,l] = Engine.rgbToHsl(state.roles.action);
    state.settings = { hue:Math.round(h), saturation:Math.round(Math.max(12,s)),
      brightness:Math.round(Engine.clamp(l,16,75)), pastel:80,
      harmony:"split", theme:preset.theme };
    state.locked.clear();
    state.overrides = {};
    state.manuallyChanged = false;
    state.selected = "action";
    $("sync-status").textContent = "Đã tải " + preset.name;
    render();
    motion($("preview-panel"),[
      {transform:"translate3d(0,0,0)",opacity:0.88},
      {transform:"translate3d(0,0,0)",opacity:1}
    ],motionTiming.feedback);
  }
  function changeSettings(patch) {
    remember();
    Object.assign(state.settings, patch);
    const generated = Engine.generate(state.settings);
    for (const role of Object.keys(state.overrides)) {
      if (state.locked.has(role) && generated[role]) generated[role] = state.overrides[role];
    }
    state.roles = generated;
    state.manuallyChanged = true;
    $("sync-status").textContent = "Tùy chỉnh đang hoạt động";
    render();
  }
  function editRole(role, hex, lock = true) {
    if (!(role in state.roles)) return;
    let normalized;
    try { normalized = Engine.normalizeHex(hex); }
    catch (_) {
      showHexError("Mã màu không hợp lệ. Nhập #RGB hoặc #RRGGBB, ví dụ #59449B.");
      return;
    }
    remember();
    clearHexError();
    state.roles[role] = normalized;
    if (lock) {
      state.locked.add(role);
      state.overrides[role] = normalized;
    }
    state.manuallyChanged = true;
    state.selected = role;
    $("sync-status").textContent = "Token đã tùy chỉnh";
    render();
  }
  function loadControls() {
    $("preset-select").innerHTML = presets.map(p =>
      `<option value="${p.id}">${escapeHtml(p.name)} · ${p.theme === "dark" ? "Dark" : "Light"}</option>`
    ).join("");
    for (const id of ["mix-a","mix-b"]) {
      $(id).innerHTML = Object.entries(roleDescriptions).map(([name,label]) =>
        `<option value="${name}">${escapeHtml(label)}</option>`
      ).join("");
    }
  }
  const escapeHtml = text => String(text).replace(/[&<>"']/g, ch =>
    ({ "&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;", "'":"&#39;" }[ch])
  );
  function render() {
    const r=state.roles, s=state.settings;
    $("preset-select").value = state.presetId;
    $("role-count").textContent = Object.keys(r).length;
    const results = Engine.audit(r);
    const passed = results.filter(x=>x.pass).length;
    $("contrast-percent").textContent = passed + "/" + results.length;
    $("current-mode").textContent = ({analogous:"Analogous",complementary:"Complement",split:"Split",
      triadic:"Triadic",tetradic:"Tetradic",monochromatic:"Mono"})[s.harmony];
    $("theme-light").classList.toggle("active",s.theme==="light");
    $("theme-dark").classList.toggle("active",s.theme==="dark");
    $("theme-light").setAttribute("aria-pressed",s.theme==="light");
    $("theme-dark").setAttribute("aria-pressed",s.theme==="dark");
    const presetRoles=["background","surfaceSubtle","action","accent","accentAlt"];
    const presetStrip=$("preset-strip");
    if(presetStrip.children.length!==presetRoles.length) {
      presetStrip.innerHTML=presetRoles.map(()=>"<span></span>").join("");
    }
    presetRoles.forEach((key,i)=>{
      const chip=presetStrip.children[i];
      chip.title=key+": "+r[key];
      chip.style.backgroundColor=r[key];
    });
    for (const [field,unit] of [["hue","°"],["saturation","%"],["brightness","%"],["pastel","%"]]) {
      $(field+"-slider").value = Math.round(s[field]);
      $(field+"-value").textContent = Math.round(s[field]) + unit;
    }
    const wheel=$("wheel"), angle=(360-s.hue)*Math.PI/180;
    const radius=wheel.offsetWidth/2-13;
    $("wheel-handle").style.left="calc(50% + "+(Math.sin(angle)*radius).toFixed(2)+"px)";
    $("wheel-handle").style.top="calc(50% - "+(Math.cos(angle)*radius).toFixed(2)+"px)";
    wheel.setAttribute("aria-valuenow",Math.round(s.hue));
    wheel.setAttribute("aria-valuetext",Math.round(s.hue)+" độ");
    $("wheel-color-value").textContent = r.action;
    $("wheel-preview").style.background = r.action;
    const harmonyValues=Engine.harmony(s.hue,s.harmony);
    $("harmony-name").textContent = ({
      analogous:"Analogous",complementary:"Complementary",split:"Split complementary",
      triadic:"Triadic",tetradic:"Tetradic",monochromatic:"Monochromatic"
    })[s.harmony];
    const harmonyPreview=$("harmony-preview");
    if(harmonyPreview.children.length!==harmonyValues.length) {
      harmonyPreview.innerHTML=harmonyValues.map(()=>
        '<button type="button"></button>').join("");
    }
    harmonyValues.forEach((h,i)=>{
      const shade=Engine.hslToHex(h,s.saturation,s.harmony==="monochromatic" ? [30,50,70][i] : 50);
      const chip=harmonyPreview.children[i];
      chip.dataset.hue=h.toFixed(1);
      chip.style.backgroundColor=shade;
      chip.classList.toggle("active",Math.abs(h-s.hue)<1);
      chip.setAttribute("aria-label","Sử dụng sắc "+Math.round(h)+" độ");
      chip.title=shade+" / "+Math.round(h)+"°";
    });
    document.querySelectorAll("[data-harmony]").forEach(b=>{
      const selected=b.dataset.harmony===s.harmony;
      b.classList.toggle("active",selected);
      b.setAttribute("aria-pressed",selected);
    });
    renderPreview();
    renderMixer();
    renderInspector();
    renderAudit(results);
    renderView();
    $("undo-btn").disabled=!undoHistory.length;
    storageSave();
  }
  function renderPreview() {
    const root=$("live-preview"), r=state.roles;
    const map = {
      "--c-background":"background","--c-surface":"surface","--c-surface-subtle":"surfaceSubtle",
      "--c-ink":"textPrimary","--c-muted":"textSecondary","--c-action":"action",
      "--c-on-action":"onAction","--c-accent":"accent","--c-on-accent":"onAccent",
      "--c-alt":"accentAlt","--c-on-alt":"onAccentAlt","--c-running":"chartRunning",
      "--c-cycling":"chartCycling","--c-walking":"chartWalking","--c-border":"borderStrong",
      "--c-focus":"focus","--c-success":"success","--c-on-success":"onSuccess",
      "--c-error":"error","--c-on-error":"onError"
    };
    for (const [css,role] of Object.entries(map)) root.style.setProperty(css,r[role]);
    root.style.setProperty("--c-on-cycling",Engine.onColor(r.chartCycling));
    root.style.setProperty("--c-on-walking",Engine.onColor(r.chartWalking));
    $("hero-gradient").style.setProperty("--studio-gradient-a",r.action);
    $("hero-gradient").style.setProperty("--studio-gradient-b",r.accent);
    // Gradient text is computed independently so pastel-heavy mixes never hide it.
    $("hero-gradient").style.color=Engine.onColor(Engine.mix(r.action,r.accent,30));
    const cards=[
      ["Primary + Accent","action","accent"],["Accent + Mint","accent","accentAlt"],
      ["Tri-color blend","chartCycling","chartWalking"]
    ];
    const gradientCards=$("gradient-cards");
    if(gradientCards.children.length!==cards.length) {
      gradientCards.innerHTML=cards.map(([label])=>"<div>"+escapeHtml(label)+"</div>").join("");
    }
    cards.forEach(([label,a,b],i)=>{
      const card=gradientCards.children[i];
      card.style.setProperty("--studio-gradient-a",r[a]);
      card.style.setProperty("--studio-gradient-b",r[b]);
      card.style.color=Engine.onColor(Engine.mix(r[a],r[b],50));
    });
  }
  function renderMixer() {
    const r=state.roles;
    $("mix-a").value=state.mixA; $("mix-b").value=state.mixB;
    $("mix-slider").value=state.mixPercent;
    $("mix-value").textContent=state.mixPercent+"%";
    const a=r[state.mixA],b=r[state.mixB];
    const mixed=Engine.mix(a,b,state.mixPercent,state.mixMethod);
    const stops=Array.from({length:21},(_,i)=>Engine.mix(a,b,i*5,state.mixMethod)+" "+(i*5)+"%").join(",");
    $("mix-track").style.background="linear-gradient(90deg,"+stops+")";
    $("mix-cursor").style.left=state.mixPercent+"%";
    $("mixed-chip").querySelector("i").style.background=mixed;
    $("mixed-chip").querySelector("span").textContent=mixed;
    document.querySelectorAll("[data-method]").forEach(b=>{
      const active=b.dataset.method===state.mixMethod;
      b.classList.toggle("active",active);
      b.setAttribute("aria-pressed",active);
    });
  }
  function renderInspector() {
    const r=state.roles, selected=state.selected, shade=r[selected];
    $("selected-kind").textContent=kindLabels[selected] || "SEMANTIC";
    $("selected-role-name").textContent=roleDescriptions[selected];
    $("selected-hex-label").textContent=shade;
    $("selected-color-native").value=shade;
    $("selected-hex-input").value=shade;
    $("selected-swatch").style.background=shade;
    $("selected-swatch").style.color=Engine.onColor(shade);
    const locked=state.locked.has(selected);
    $("lock-selected").textContent=locked?"Đã khóa":"Khóa";
    $("lock-selected").classList.toggle("active",locked);
    $("lock-selected").setAttribute("aria-pressed",locked);
    $("selected-help").textContent=locked
      ?"Token này không đổi khi kéo vòng sắc hoặc thông số."
      :"Token chưa khóa: kéo màu chính sẽ cập nhật token này.";
    const tones=Engine.tones(shade), ramp=$("tone-ramp");
    if(ramp.children.length!==tones.length)ramp.innerHTML=tones.map(()=>
      '<button type="button"></button>').join("");
    tones.forEach((hex,i)=>{
      const chip=ramp.children[i];
      chip.dataset.tone=hex;
      chip.title="Tone "+(i+1)+": "+hex;
      chip.setAttribute("aria-label","Áp dụng sắc độ "+hex);
      chip.style.backgroundColor=hex;
    });
    const roles=Object.keys(roleDescriptions);
    $("token-total").textContent=roles.length+" COLORS";
    const tokens=$("token-list");
    if(tokens.children.length!==roles.length) {
      tokens.innerHTML=roles.map(key=>`
        <button type="button" class="token-item" data-token="${key}">
          <i aria-hidden="true"></i><span><strong>${escapeHtml(roleDescriptions[key])}</strong>
          <small></small></span><b class="token-lock" aria-hidden="true" hidden>●</b></button>`
      ).join("");
    }
    roles.forEach((key,i)=>{
      const token=tokens.children[i];
      token.classList.toggle("active",selected===key);
      token.setAttribute("aria-pressed",selected===key);
      token.title=roleDescriptions[key]+": "+r[key];
      token.querySelector("i").style.backgroundColor=r[key];
      token.querySelector("small").textContent=r[key];
      token.querySelector(".token-lock").hidden=!state.locked.has(key);
    });
  }
  function renderAudit(results) {
    const good=results.filter(x=>x.pass).length;
    $("audit-badge").textContent=good+" / "+results.length;
    $("audit-badge").classList.toggle("bad",good!==results.length);
    $("audit-badge").classList.toggle("good",good===results.length);
    $("audit-progress").style.width=(good/results.length*100)+"%";
    $("audit-progress").style.background=good===results.length?"#37A374":"#D15F6E";
    $("contrast-list").innerHTML=results.map(row=>
      `<div class="contrast-row ${row.pass?"":"bad"}" title="${row.foreground} / ${row.background} · tối thiểu ${row.minimum}:1">
        <span>${escapeHtml(roleDescriptions[row.foreground])} / ${escapeHtml(roleDescriptions[row.background])}</span>
        <strong>${row.ratio.toFixed(2)}:1</strong><i aria-label="${row.pass?"Đạt":"Không đạt"}">${row.pass?"✓":"!"}</i></div>`
    ).join("");
    $("auto-repair").disabled=good===results.length;
  }
  function renderView() {
    const switched=lastRenderedView!==null && lastRenderedView!==state.view;
    const preview=$("live-preview");
    const oldHeight=switched ? preview.getBoundingClientRect().height : 0;
    if(switched && viewAnimation){viewAnimation.cancel();viewAnimation=null;}
    if(switched && previewHeightAnimation){
      previewHeightAnimation.cancel();
      previewHeightAnimation=null;
    }
    for (const id of ["dashboard","components","gradient"]) {
      const active=id===state.view;
      $("tab-"+id).classList.toggle("active",active);
      $("tab-"+id).setAttribute("aria-selected",active);
      $("tab-"+id).tabIndex=active?0:-1;
      $(id+"-view").hidden=!active;
    }
    if(switched || lastRenderedView===null)updateTabIndicator();
    if(switched) {
      viewAnimation=motion($(state.view+"-view"),[
        {opacity:0,transform:"translate3d(0,12px,0)"},
        {opacity:1,transform:"translate3d(0,0,0)"}
      ],motionTiming.panel);
      const newHeight=preview.getBoundingClientRect().height;
      if(Math.abs(oldHeight-newHeight)>2 && !reduceMotion()){
        preview.style.overflow="hidden";
        const animation=motion(preview,[
          {height:oldHeight+"px"},
          {height:newHeight+"px"}
        ],{duration:380,easing:"cubic-bezier(.2,.75,.3,1)"});
        previewHeightAnimation=animation;
        animation.onfinish=()=>{
          if(previewHeightAnimation!==animation)return;
          preview.style.removeProperty("overflow");
          previewHeightAnimation=null;
        };
      }
    }
    lastRenderedView=state.view;
  }
  function renderDemoPeriod(period) {
    const sample=demoPeriods[period];
    if(!sample)return;
    const bars=Array.from(document.querySelectorAll(".chart-bars .bar-cell"));
    const summary=[];
    sample.entries.forEach(([category,value],i)=>{
      const bar=bars[i].querySelector("i");
      const scaled=Math.max(3,Math.min(100,value/12*100));
      bar.className="bar-"+category+(scaled*1.4<22?" bar-short":"");
      bar.style.setProperty("--bar-size",scaled.toFixed(2)+"%");
      bars[i].title=days[i]+": "+value.toFixed(1)+" km ("+category+") — dữ liệu mẫu";
      summary.push(days[i]+" "+value.toFixed(1)+" km");
    });
    const total=sample.entries.reduce((sum,row)=>sum+row[1],0);
    $("chart-data-summary").textContent=sample.name+" · "+
      total.toFixed(1)+" km · dữ liệu minh họa";
    document.querySelector(".chart-bars").setAttribute("aria-label",
      sample.name+": "+summary.join("; ")+
      ". Tổng "+total.toFixed(1)+" km. Đây là dữ liệu minh họa.");
    $("chart-period-select").value=period;
  }
  function repairContrast() {
    const r={...state.roles};
    remember();
    let count=0;
    // Explicit repair may modify an originally locked custom role.
    for (let pass=0;pass<3;pass++) {
      const fails=Engine.audit(r).filter(x=>!x.pass);
      if(!fails.length)break;
      for (const f of fails) {
        const role=f.foreground;
        let replacement;
        if (role==="onAction") {
          const candidates=["#FFFFFF","#171421"];
          replacement=candidates.sort((a,b)=>
            Math.min(Engine.contrast(b,r.action),Engine.contrast(b,r.actionHover)) -
            Math.min(Engine.contrast(a,r.action),Engine.contrast(a,r.actionHover)))[0];
        } else if (role==="onAccent"||role==="onAccentAlt"||role==="onSuccess"||role==="onError") {
          replacement=Engine.onColor(r[f.background]);
        } else {
          replacement=Engine.ensureContrast(r[role],r[f.background],f.minimum);
        }
        if (r[role]!==replacement) {
          r[role]=replacement;state.overrides[role]=replacement;state.locked.add(role);count++;
        }
      }
    }
    state.roles=r;
    state.manuallyChanged=true;
    render();
    toast(Engine.audit(r).every(x=>x.pass)?"Đã điều chỉnh "+count+" token theo ngưỡng AA.":"Vẫn còn cặp màu chưa đạt; cần chỉnh thủ công.");
  }
  function wheelUpdate(event) {
    const bounds=$("wheel").getBoundingClientRect();
    const dx=event.clientX-(bounds.left+bounds.width/2);
    const dy=event.clientY-(bounds.top+bounds.height/2);
    const angle=(Math.atan2(dx,-dy)*180/Math.PI+360)%360;
    changeSettings({hue:Math.round(Engine.hue(360-angle))%360});
  }
  function asExport() {
    return {
      schemaVersion:1,tool:"Agent Company OS Color Studio",
      basePreset:state.presetId,theme:state.settings.theme,
      settings:{...state.settings},lockedRoles:[...state.locked],
      roles:{...state.roles},
      audit:{pairs:Engine.audit(state.roles).map(x=>({...x,ratio:Number(x.ratio.toFixed(3))})),
        passes:Engine.audit(state.roles).filter(x=>x.pass).length,required:18},
      note:"WCAG ratios use opaque sRGB values, not rendered gradients, alpha, images or all interactive states."
    };
  }
  async function copy(text) {
    try {
      if (navigator.clipboard && window.isSecureContext) {
        await navigator.clipboard.writeText(text);
      } else {
        const input=document.createElement("textarea");
        input.value=text;
        input.style.position="fixed";input.style.opacity="0";
        document.body.append(input);input.select();
        if (!document.execCommand("copy")) throw new Error("Copy not supported");
        input.remove();
      }
      toast("Đã sao chép mã CSS.");
    } catch (_) { toast("Không thể tự sao chép. Dùng Xuất JSON hoặc mở file trong editor."); }
  }
  function exportFile(content,filename) {
    const blob=new Blob([content],{type:"application/json;charset=utf-8"});
    const url=URL.createObjectURL(blob);
    const a=document.createElement("a");
    a.href=url;a.download=filename;document.body.append(a);a.click();a.remove();
    setTimeout(()=>URL.revokeObjectURL(url),1000);
    toast("Đã tạo file JSON: "+filename);
  }
  function bind() {
    const mobile=window.matchMedia("(max-width:740px)");
    advanceAnimation(!mobile.matches,false);
    mobile.addEventListener("change",()=>advanceAnimation(!mobile.matches,false));
    $("advanced-controls").querySelector("summary").addEventListener("click",e=>{
      if(!mobile.matches)return;
      e.preventDefault();
      advanceAnimation(!advancedTargetOpen);
    });
    $("step-tune").addEventListener("click",()=>{
      advanceAnimation(true);
    });
    window.addEventListener("resize",updateTabIndicator,{passive:true});
    $("preset-select").addEventListener("change",e=>loadPreset(e.target.value));
    $("undo-btn").addEventListener("click",undo);
    $("reset-btn").addEventListener("click",()=>{
      if(state.manuallyChanged && !window.confirm("Khôi phục bảng màu gốc? Màu tùy chỉnh sẽ được thay bằng preset; bạn có thể Hoàn tác sau đó."))return;
      loadPreset(state.presetId);
      toast("Đã khôi phục preset. Bạn có thể hoàn tác.");
    });
    $("chart-period-select").addEventListener("change",e=>renderDemoPeriod(e.target.value));
    $("demo-workout").addEventListener("click",()=>{
      $("demo-feedback").hidden=false;
      toast("Đây là bản xem thử: không tạo hoạt động thật.");
    });
    $("theme-light").addEventListener("click",()=>changeSettings({theme:"light"}));
    $("theme-dark").addEventListener("click",()=>changeSettings({theme:"dark"}));
    document.querySelectorAll("[data-harmony]").forEach(btn=>
      btn.addEventListener("click",()=>changeSettings({harmony:btn.dataset.harmony})));
    const wheel=$("wheel");let dragging=false;
    wheel.addEventListener("pointerdown",event=>{
      dragging=true;wheel.classList.add("is-scrubbing");
      document.body.classList.add("is-scrubbing");
      wheel.setPointerCapture(event.pointerId);wheelUpdate(event);
    });
    wheel.addEventListener("pointermove",event=>{if(dragging)wheelUpdate(event);});
    function endDrag(){
      dragging=false;wheel.classList.remove("is-scrubbing");
      document.body.classList.remove("is-scrubbing");
    }
    wheel.addEventListener("pointerup",endDrag);
    wheel.addEventListener("pointercancel",endDrag);
    wheel.addEventListener("keydown",event=>{
      const delta=event.shiftKey?10:1;
      if (event.key==="ArrowRight"||event.key==="ArrowUp")changeSettings({hue:(state.settings.hue+delta)%360});
      else if(event.key==="ArrowLeft"||event.key==="ArrowDown")changeSettings({hue:Engine.hue(state.settings.hue-delta)});
      else if(event.key==="Home")changeSettings({hue:0});
      else if(event.key==="End")changeSettings({hue:359});
      else return;
      event.preventDefault();
    });
    $("harmony-preview").addEventListener("click",event=>{
      const btn=event.target.closest("[data-hue]");
      if(btn)changeSettings({hue:Number(btn.dataset.hue)});
    });
    for (const field of ["hue","saturation","brightness","pastel"]) {
      const slider=$(field+"-slider");
      slider.addEventListener("pointerdown",()=>document.body.classList.add("is-scrubbing"));
      for(const event of ["pointerup","pointercancel","blur"])
        slider.addEventListener(event,()=>document.body.classList.remove("is-scrubbing"));
      slider.addEventListener("input",e=>changeSettings({[field]:Number(e.target.value)}));
    }
    document.querySelectorAll("[data-view]").forEach(btn=>
      btn.addEventListener("click",()=>{state.view=btn.dataset.view;renderView();storageSave();}));
    $("tab-dashboard").parentElement.addEventListener("keydown",e=>{
      const ids=["dashboard","components","gradient"];
      const index=ids.indexOf(state.view);
      let next=index;
      if(e.key==="ArrowRight")next=(index+1)%ids.length;
      else if(e.key==="ArrowLeft")next=(index+ids.length-1)%ids.length;
      else if(e.key==="Home")next=0;
      else if(e.key==="End")next=ids.length-1;
      else return;
      e.preventDefault();
      state.view=ids[next];renderView();$("tab-"+ids[next]).focus();storageSave();
    });
    const animateMix=()=>motion($("mix-track"),[
      {opacity:.65,transform:"scaleY(.96)"},
      {opacity:1,transform:"scaleY(1)"}
    ],motionTiming.feedback);
    $("mix-a").addEventListener("change",e=>{state.mixA=e.target.value;renderMixer();animateMix();storageSave();});
    $("mix-b").addEventListener("change",e=>{state.mixB=e.target.value;renderMixer();animateMix();storageSave();});
    $("mix-slider").addEventListener("input",e=>{state.mixPercent=Number(e.target.value);renderMixer();storageSave();});
    document.querySelectorAll("[data-method]").forEach(btn=>
      btn.addEventListener("click",()=>{
        state.mixMethod=btn.dataset.method;renderMixer();animateMix();storageSave();
      }));
    for (const [button,role,word] of [["mix-accent","accent","Accent 1"],["mix-accent-alt","accentAlt","Accent 2"]]) {
      $(button).addEventListener("click",()=>{
        remember();
        const result=Engine.mix(state.roles[state.mixA],state.roles[state.mixB],
          state.mixPercent,state.mixMethod);
        state.roles[role]=result;
        state.roles[role==="accent"?"onAccent":"onAccentAlt"]=Engine.onColor(result);
        for (const key of [role,role==="accent"?"onAccent":"onAccentAlt"]) {
          state.overrides[key]=state.roles[key];state.locked.add(key);
        }
        state.selected=role;state.manuallyChanged=true;render();
        toast(word+" đã nhận màu pha "+result);
      });
    }
    $("token-list").addEventListener("click",e=>{
      const element=e.target.closest("[data-token]");if(!element)return;
      state.selected=element.dataset.token;clearHexError();renderInspector();storageSave();
    });
    $("tone-ramp").addEventListener("click",e=>{
      const element=e.target.closest("[data-tone]");
      if(element)editRole(state.selected,element.dataset.tone);
    });
    $("apply-hex").addEventListener("click",()=>editRole(state.selected,$("selected-hex-input").value));
    $("selected-hex-input").addEventListener("keydown",e=>{
      if(e.key==="Enter")editRole(state.selected,e.target.value);
    });
    $("selected-color-native").addEventListener("input",e=>editRole(state.selected,e.target.value));
    $("lock-selected").addEventListener("click",()=>{
      remember();
      if(state.locked.has(state.selected)) {
        state.locked.delete(state.selected);delete state.overrides[state.selected];toast("Đã mở khóa màu.");
      } else {
        state.locked.add(state.selected);
        state.overrides[state.selected]=state.roles[state.selected];
        toast("Đã khóa màu "+state.roles[state.selected]);
      }
      renderInspector();storageSave();
    });
    $("auto-repair").addEventListener("click",repairContrast);
    $("copy-css-btn").addEventListener("click",()=>copy(Engine.css(state.roles)));
    $("export-json-btn").addEventListener("click",()=>
      exportFile(JSON.stringify(asExport(),null,2),"chroma-"+state.presetId+"-"+state.settings.theme+".json"));
  }
  loadControls();storageRestore();
  if (!state.manuallyChanged) {
    const preset=sourcePreset(),[h,s,l]=Engine.rgbToHsl(preset.roles.action);
    state.settings={...state.settings,hue:Math.round(h),saturation:Math.round(s),brightness:Math.round(l),theme:preset.theme};
  }
  bind();render();
  renderDemoPeriod("current");
  globalThis.ColorStudio = {
    getState:()=>JSON.parse(JSON.stringify(asExport())),
    applyPreset:id=>loadPreset(id),
    editRole:(role,color)=>editRole(role,color),
    setControls:changeSettings,
    repair:repairContrast,
    getContrast:()=>Engine.audit(state.roles)
  };
})();
