// Monta a composição vertical no After Effects a partir de SPEC (gerado por editar.py) e põe na fila de render.
// Elementos: hook (capa, quadro 0) · chat (texto digitado) · pill (confirmação) · notif (notificação) · lista (itens 1 a 1) · cta (chamada final).
(function () {
  var S = __SPEC__;
  var M = S.marca, W = 1080, H = 1920;
  function hex(h) { h = h.replace('#', ''); return [parseInt(h.substr(0, 2), 16) / 255, parseInt(h.substr(2, 2), 16) / 255, parseInt(h.substr(4, 2), 16) / 255]; }
  var YEL = hex(M.cores.destaque), GRN = hex(M.cores.verde), BLU = hex(M.cores.azul), NAV = hex(M.cores.fundo), WHT = hex(M.cores.texto), GRY = hex(M.cores.cinza);
  var COR = { destaque: YEL, verde: GRN, azul: BLU, fundo: NAV };
  var FB = M.fontes.black, FX = M.fontes.extrabold, FS = M.fontes.semibold;
  var LJ = ParagraphJustification.LEFT_JUSTIFY;

  app.beginSuppressDialogs();
  if (app.project && app.project.dirty && app.project.numItems > 0) { app.endSuppressDialogs(false); throw Error('Projeto com alteracoes nao salvas aberto no After Effects: salve ou feche antes de rodar o editar.py'); }
  if (app.project) app.project.close(CloseOptions.DO_NOT_SAVE_CHANGES);
  var pr = app.newProject();
  var clip = pr.importFile(new ImportOptions(File(S.clip)));
  var logo = M.logo ? pr.importFile(new ImportOptions(File(M.logo))) : null;
  var DUR = clip.duration, FPS = clip.frameRate || 25;
  var C = pr.items.addComp(S.nome, W, H, 1, DUR, FPS);
  var V = C.layers.add(clip); V.name = 'VIDEO BASE'; V.audioEnabled = false;

  function tr(L, p) { return L.property('ADBE Transform Group').property(p); }
  // ZOOM in/out ancorado no rosto (empurrão lento + punch-in alternados, nada parado > 3 s)
  if (S.zoom && S.zoom.keys && S.zoom.keys.length) {
    var srcW = clip.width, srcH = clip.height, kx = srcW / W, ky = srcH / H;
    tr(V, 'ADBE Anchor Point').setValue([S.zoom.anchor[0] * kx, S.zoom.anchor[1] * ky]);
    tr(V, 'ADBE Position').setValue([S.zoom.anchor[0], S.zoom.anchor[1]]);
    var base = Math.max(W / srcW, H / srcH) * 100, ZS = tr(V, 'ADBE Scale');
    for (var z = 0; z < S.zoom.keys.length; z++) { var zk = S.zoom.keys[z], sv = base * zk[1] / 100; ZS.setValueAtTime(zk[0], [sv, sv]); }
    var ez = new KeyframeEase(0, 40);
    for (z = 1; z <= ZS.numKeys; z++) { try { ZS.setTemporalEaseAtKey(z, [ez, ez, ez], [ez, ez, ez]); } catch (x) {} }
  }
  function ease(prop) {
    var e = new KeyframeEase(0, 75);
    for (var k = 1; k <= prop.numKeys; k++) {
      var n = prop.value instanceof Array ? prop.value.length : 1, a = [];
      for (var i = 0; i < n; i++) a.push(e);
      try { prop.setTemporalEaseAtKey(k, a, a); } catch (x) {}
    }
  }
  function box(name, w, h, r, col, op) {
    var L = C.layers.addShape(); L.name = name;
    var c = L.property('ADBE Root Vectors Group').addProperty('ADBE Vector Group').property('ADBE Vectors Group');
    var rc = c.addProperty('ADBE Vector Shape - Rect');
    rc.property('ADBE Vector Rect Size').setValue([w, h]); rc.property('ADBE Vector Rect Roundness').setValue(r);
    var f = c.addProperty('ADBE Vector Graphic - Fill'); f.property('ADBE Vector Fill Color').setValue(col);
    if (op !== undefined) f.property('ADBE Vector Fill Opacity').setValue(op);
    var sh = L.property('ADBE Effect Parade').addProperty('ADBE Drop Shadow');
    sh.property('ADBE Drop Shadow-0002').setValue(40); sh.property('ADBE Drop Shadow-0004').setValue(18); sh.property('ADBE Drop Shadow-0005').setValue(40);
    return L;
  }
  function txt(name, s, font, size, col, just) {
    var L = C.layers.addText(s); L.name = name;
    var p = L.property('ADBE Text Properties').property('ADBE Text Document'), d = p.value;
    d.resetCharStyle(); d.font = font; d.fontSize = size; d.fillColor = col; d.applyFill = true; d.applyStroke = false;
    d.justification = just || ParagraphJustification.CENTER_JUSTIFY; d.leading = size * 1.15; p.setValue(d);
    if (d.justification == ParagraphJustification.CENTER_JUSTIFY) {
      var r = L.sourceRectAtTime(0, false); tr(L, 'ADBE Anchor Point').setValue([r.left + r.width / 2, r.top + r.height / 2]);
    }
    return L;
  }
  function grupo(name, pos, t0, t1, mode) {
    var N = C.layers.addNull(DUR); N.name = name; N.enabled = false;
    var P = tr(N, 'ADBE Position'), Sc = tr(N, 'ADBE Scale'), a = 0.28;
    if (mode === 'pop') { Sc.setValueAtTime(t0, [0, 0]); Sc.setValueAtTime(t0 + a * 0.7, [108, 108]); Sc.setValueAtTime(t0 + a, [100, 100]); P.setValue(pos); }
    else if (mode === 'down') { P.setValueAtTime(t0, [pos[0], -260]); P.setValueAtTime(t0 + a, [pos[0], pos[1] + 14]); P.setValueAtTime(t0 + a + 0.12, pos); }
    else if (mode === 'up') { P.setValueAtTime(t0, [pos[0], pos[1] + 300]); P.setValueAtTime(t0 + a, [pos[0], pos[1] - 12]); P.setValueAtTime(t0 + a + 0.12, pos); }
    else if (mode === 'left') { P.setValueAtTime(t0, [-500, pos[1]]); P.setValueAtTime(t0 + a, [pos[0] + 14, pos[1]]); P.setValueAtTime(t0 + a + 0.12, pos); }
    else if (mode === 'static-punch') { P.setValue(pos); Sc.setValueAtTime(0, [100, 100]); Sc.setValueAtTime(0.5, [104, 104]); Sc.setValueAtTime(1.0, [100, 100]); }
    if (t1 < DUR - 0.05) { Sc.setValueAtTime(t1 - 0.18, [100, 100]); Sc.setValueAtTime(t1, [0, 0]); }
    ease(P); ease(Sc); return N;
  }
  function filho(L, N, rel, t0, t1) { L.parent = N; tr(L, 'ADBE Position').setValue(rel); L.inPoint = t0; L.outPoint = t1; return L; }
  function logoL(N, rel, sc, t0, t1) { if (!logo) return null; var l = C.layers.add(logo); tr(l, 'ADBE Scale').setValue([sc, sc]); return filho(l, N, rel, t0, t1); }
  function digita(L, a, b) {
    var an = L.property('ADBE Text Properties').property('ADBE Text Animators').addProperty('ADBE Text Animator');
    an.property('ADBE Text Animator Properties').addProperty('ADBE Text Opacity').setValue(0);
    var sel = an.property('ADBE Text Selectors').addProperty('ADBE Text Selector');
    var st = sel.property('ADBE Text Percent Start'); st.setValueAtTime(a, 0); st.setValueAtTime(b, 100);
  }

  var E = S.elementos;
  for (var i = 0; i < E.length; i++) {
    var e = E[i], t0 = e.t0, t1 = Math.min(e.t1, DUR), G, k;
    if (e.tipo === 'hook') { // capa: pronto no quadro 0
      G = grupo('HOOK', [540, e.y || 360], 0, t1, 'static-punch');
      filho(box('hook_box', 940, 270, 40, NAV, 96), G, [0, 0], 0, t1);
      filho(box('hook_faixa', 940, 12, 6, YEL), G, [0, 129], 0, t1);
      filho(txt('hook_l1', e.l1, FB, e.size || 74, WHT), G, [0, -48], 0, t1);
      filho(txt('hook_l2', e.l2, FB, e.size || 74, YEL), G, [0, 46], 0, t1);
      logoL(G, [440, -125], 62, 0, t1);
    } else if (e.tipo === 'chat') {
      G = grupo('CHAT_' + i, [520, e.y || 1150], t0, t1, 'up');
      var linhas = e.texto.split('\r').length, h = 150 + linhas * 52;
      filho(box('chat_card', 900, h, 36, WHT), G, [0, 0], t0, t1);
      filho(box('chat_dot', 22, 22, 11, BLU), G, [-405, -h / 2 + 39], t0, t1);
      filho(txt('chat_header', e.header || M.chat_cabecalho, FS, 30, GRY, LJ), G, [-380, -h / 2 + 50], t0, t1);
      var body = filho(txt('chat_texto', e.texto, FS, 44, NAV, LJ), G, [-410, -h / 2 + 122], t0, t1);
      digita(body, e.ta, e.tb);
    } else if (e.tipo === 'pill') {
      G = grupo('PILL_' + i, [520, e.y || 1390], t0, t1, 'pop');
      filho(box('pill_box', e.w || 780, 96, 48, COR[e.cor || 'verde'] || GRN), G, [0, 0], t0, t1);
      filho(txt('pill_txt', e.texto, FX, 38, WHT), G, [0, 0], t0, t1);
    } else if (e.tipo === 'notif') {
      G = grupo('NOTIF_' + i, [530, e.y || 250], t0, t1, 'down');
      filho(box('notif_card', 960, 210, 40, NAV, 92), G, [0, 0], t0, t1);
      logoL(G, [-385, 0], 66, t0, t1);
      filho(txt('notif_titulo', e.titulo, FS, 30, YEL, LJ), G, [-300, -38], t0, t1);
      filho(txt('notif_corpo', e.corpo, FS, 36, WHT, LJ), G, [-300, 12], t0, t1);
    } else if (e.tipo === 'lista') { // título + itens que entram na palavra de cada um
      var y0 = e.y || 1080, n = e.itens.length;
      G = grupo('LISTA_' + i, [520, y0], t0, t1, 'up');
      filho(box('lista_titulo_box', 900, 100, 30, NAV, 96), G, [0, 0], t0, t1);
      filho(txt('lista_titulo', e.titulo, FB, 50, WHT), G, [0, 0], t0, t1);
      var cores = [BLU, GRN, YEL, BLU, GRN];
      for (k = 0; k < n; k++) {
        var ti = e.tempos[k], Gi = grupo('ITEM_' + i + '_' + k, [0, 125 + k * 112], ti, t1, 'left'); Gi.setParentWithJump(G);
        filho(box('item_box', 900, 96, 28, WHT), Gi, [0, 0], ti, t1);
        filho(box('item_tag', 18, 60, 9, cores[k % 5]), Gi, [-420, 0], ti, t1);
        filho(txt('item_txt', e.itens[k], FX, 42, NAV, LJ), Gi, [-385, 15], ti, t1);
      }
    } else if (e.tipo === 'cta') {
      G = grupo('CTA', [520, e.y || 1250], t0, DUR, 'pop');
      filho(box('cta_l1_box', 820, 116, 30, NAV, 96), G, [0, -150], t0, DUR);
      filho(txt('cta_l1', e.l1 || M.cta.l1, FB, 62, WHT), G, [0, -150], t0, DUR);
      filho(box('cta_l2_box', 900, 230, 34, YEL), G, [0, 40], t0, DUR);
      filho(txt('cta_l2a', e.l2 || M.cta.l2, FB, 64, NAV), G, [0, -12], t0, DUR);
      filho(txt('cta_l2b', e.l3 || M.cta.l3, FB, 92, NAV), G, [0, 82], t0, DUR);
      var bar = [BLU, GRN, YEL]; for (k = 0; k < 3; k++) filho(box('cta_bar' + k, 200, 12, 6, bar[k]), G, [-220 + k * 220, 178], t0, DUR);
    }
  }

  var rq = pr.renderQueue.items.add(C);
  try { rq.applyTemplate('Melhores configurações'); } catch (x) { try { rq.applyTemplate('Best Settings'); } catch (x2) {} }
  var om = rq.outputModule(1), tpl = om.templates, pick = null;
  for (var t = 0; t < tpl.length; t++) { if (tpl[t].indexOf('H.264') >= 0 && tpl[t].indexOf('40 Mbps') >= 0) pick = tpl[t]; }
  if (!pick) for (t = 0; t < tpl.length; t++) { if (tpl[t].indexOf('H.264') >= 0) { pick = tpl[t]; break; } }
  if (pick) om.applyTemplate(pick);
  om.file = File(S.out_ae);
  pr.save(File(S.aep));
  app.endSuppressDialogs(false);
  return 'OK layers=' + C.numLayers + ' dur=' + DUR.toFixed(2) + ' fps=' + FPS;
})();
