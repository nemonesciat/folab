// ---------- Photo mode: the 3D view and nothing else, for pictures ----------
// F9 (or ?photo=1 in the address) hides every panel, toolbar, handle and outline so the view fills the window; F9 or Esc
// brings them back. In it: L goes round the light (day, golden hour, and View > Night stays its own switch), P saves the
// picture as a JPG at 1920 x 1080 whatever the window's size. Nothing in the mod changes.
const PH = {on: false, light: 'day', was: null};

(function phMake(){
  const css = document.createElement('style');
  css.textContent = `
  body.photo header, body.photo .side, body.photo #status, body.photo #toast, body.photo #welcome{display:none!important}
  body.photo #view > :not(canvas){display:none!important}
  body.photo #view{cursor:default}`;
  document.head.appendChild(css);
  addEventListener('keydown', e => {
    if (typing(e)) return;
    if (e.key === 'F9'){ e.preventDefault(); photoMode(!PH.on); return; }
    if (!PH.on || e.ctrlKey || e.altKey || e.metaKey) return;
    if (e.key === 'Escape'){ e.stopImmediatePropagation(); photoMode(false); }
    else if (e.key.toLowerCase() === 'l'){ e.stopImmediatePropagation(); photoLight(PH.light === 'day' ? 'golden' : 'day'); }
    else if (e.key.toLowerCase() === 'p'){ e.stopImmediatePropagation(); photoSave(); }
  }, true);
  if (new URLSearchParams(location.search).get('photo') === '1') setTimeout(() => photoMode(true), 1500);
})();

function photoMode(on){
  PH.on = !!on;
  document.body.classList.toggle('photo', PH.on);
  if (PH.on){
    if (typeof select === 'function') select([]);
    if (W.placing) stopPlacing();
    PH.was = {grid: W.grid && W.grid.visible};
    if (W.grid) W.grid.visible = false;
  } else {
    if (W.grid && PH.was) W.grid.visible = PH.was.grid;
    photoLight('day');
  }
  if (W.gizmo) W.gizmo.visible = !PH.on;
}

// the light: 'day' as the view always is, 'golden' a low warm sun from the west with long soft light and a warm haze
const PH_GOLD = {sun: 0xffb469, hemiSky: 0xffd9a8, hemiGround: 0x4a3a30, haze: 0xf0b98a, top: 0x5d7fb5, at: [-0.8, -0.4, 0.3]};
const _phAssign = assignLights;
assignLights = () => {
  _phAssign();
  if (PH.light !== 'golden' || (typeof VT !== 'undefined' && VT.night)) return;
  if (W.outdoors){ W.sun.intensity = 1.2; W.hemi.intensity = 0.68; }
};
function photoLight(kind){
  if (typeof VT !== 'undefined' && VT.night) kind = 'day';
  const sky = typeof SKYD !== 'undefined' && SKYD.mesh ? SKYD.mesh.material.uniforms : null;
  if (kind === 'golden' && PH.light !== 'golden'){
    PH.day = {sun: W.sun.color.clone(), at: W.sun.position.clone(), hs: W.hemi.color.clone(), hg: W.hemi.groundColor.clone(),
              fog: W.scene.fog && W.scene.fog.color.clone(), bg: W.scene.background && W.scene.background.isColor && W.scene.background.clone(),
              haze: sky && sky.haze.value.clone(), top: sky && sky.top.value.clone(), dir: sky && sky.sun.value.clone()};
    W.sun.color.set(PH_GOLD.sun); W.sun.position.set(...PH_GOLD.at);
    W.hemi.color.set(PH_GOLD.hemiSky); W.hemi.groundColor.set(PH_GOLD.hemiGround);
    if (W.scene.fog) W.scene.fog.color.set(PH_GOLD.haze);
    if (W.scene.background && W.scene.background.isColor) W.scene.background.set(PH_GOLD.haze);
    if (sky){ sky.haze.value.set(PH_GOLD.haze); sky.top.value.set(PH_GOLD.top); sky.sun.value.set(...PH_GOLD.at).normalize(); }
  } else if (kind !== 'golden' && PH.light === 'golden' && PH.day){
    const d = PH.day;
    W.sun.color.copy(d.sun); W.sun.position.copy(d.at); W.hemi.color.copy(d.hs); W.hemi.groundColor.copy(d.hg);
    if (d.fog && W.scene.fog) W.scene.fog.color.copy(d.fog);
    if (d.bg && W.scene.background && W.scene.background.isColor) W.scene.background.copy(d.bg);
    if (sky && d.haze){ sky.haze.value.copy(d.haze); sky.top.value.copy(d.top); sky.sun.value.copy(d.dir); }
  }
  PH.light = kind;
  assignLights();
}

// the view as a JPG at any size (the window's own is put back straight after)
function photoShot(w, h, quality){
  w = w || 1920; h = h || 1080;
  const el = W.ren.domElement, was = {w: el.clientWidth, h: el.clientHeight, ratio: W.ren.getPixelRatio(), aspect: W.cam.aspect};
  const giz = W.gizmo.visible, out = W.outline.visible, outs = (W.outlines || []).map(o => o.visible);
  W.gizmo.visible = false; W.outline.visible = false; for (const o of W.outlines || []) o.visible = false;
  W.ren.setPixelRatio(1); W.ren.setSize(w, h, false);
  W.cam.aspect = w / h; W.cam.updateProjectionMatrix(); look();
  if (typeof SKYD !== 'undefined' && SKYD.mesh) SKYD.mesh.position.copy(W.cam.position);   // (the sky goes with the camera: it may have just jumped)
  W.ren.render(W.scene, W.cam);
  const url = el.toDataURL('image/jpeg', quality || 0.92);
  W.ren.setPixelRatio(was.ratio); W.ren.setSize(was.w, was.h, false);
  W.cam.aspect = was.aspect; W.cam.updateProjectionMatrix();
  W.gizmo.visible = giz; W.outline.visible = out; (W.outlines || []).forEach((o, i) => { o.visible = outs[i]; });
  W.ren.render(W.scene, W.cam);
  return url;
}
function photoSave(){
  const a = document.createElement('a');
  a.href = photoShot(1920, 1080);
  a.download = 'FOLab ' + ($('#s-place').textContent || 'view').replace(/[^\w ,.-]+/g, ' ').trim() + ' ' + new Date().toTimeString().slice(0, 8).replace(/:/g, '') + '.jpg';
  a.click();
}
