# Blood-Notes-Website blood-web Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Ersetze die eigenen JavaScript-Animationen der Blood-Notes-Website vollständig durch eine blood-web/Wasm-Implementierung und baue beide Sprachseiten lokal neu.

**Architecture:** Ein separater Workspace unter `website/` enthält einen statischen Site-Builder und ein gemeinsames Wasm-Island. Das Island rendert den Seiteninhalt und besitzt einen Animationsloop für Faden, Titel, Becken und Demo; dadurch sind keine Cross-Island-Nachrichten nötig.

**Tech Stack:** Blood 0.0.30, blood-web Commit `3d09b9d3a2099c84f9745422fa05c2d1a091cdfa`, `web.App`, `web.Canvas2d`, `web.build.Site`, Wasm32.

**Spec:** `docs/superpowers/specs/2027-01-01-website-blood-web-design.de.md`

## Global Constraints

- Blood 0.0.30 und der oben genannte blood-web-Commit bleiben gepinnt.
- Nur lokale Entwicklung und Verifikation; kein Commit, Push, Deployment, Nginx-/DNS-Änderung.
- `website/public`, die Desktop-App und fremde Arbeitsstand-Änderungen bleiben unverändert.
- Neuer Build nach `website/target/dist`; alte eigene `blood.js`/`demo.js` werden nicht mehr referenziert.
- blood-web-Framework-Runtime-JavaScript ist akzeptiert; eigene JavaScript-Logik wird vollständig durch Blood ersetzt.
- Beide Animationen und reduced-motion-Verhalten bleiben erhalten.

## Review Focus

- Reduced motion: kein continuous Animation Loop und keine Demo-Tippanimation; statische Darstellung bleibt.
- Fonts/DOM nicht messbar: keine Canvas-Werte mit ungültigen Null-Maßen; erst nach Messungs-/Font-Ready neu starten.
- Resize und Scroll: Knotenpositionen und Canvas-Größen werden neu gemessen, ohne State zu verlieren.
- Markdown/Unicode: Demo-Schritt zählt Zeichen statt UTF-8-Bytes und bricht Markup nicht.
- Beide Sprachseiten: `/` und `/de/` enthalten dasselbe Island und keine alten Script-Tags.

---

### Task 1: Isolierter Website-Workspace und rote Tests

**Files:**
- Create: `website/workspace.blood`
- Create: `website/site/package.blood`
- Create: `website/island/package.blood`
- Create: `website/island/island_tests.blood`
- Create: `website/site/main_tests.blood`
- Create: `website/.gitignore`

**Interfaces:**
- Produces: Workspace mit Members `site` und `island`; gepinnte `web`, `web.build`, `web.runtime`-Abhängigkeiten.
- Produces: Tests für `blood_notes_website.island.init`, `draw`, und den Site-Builder.

- [ ] **Step 1: Workspace und gepinnte Manifest-Dateien anlegen**

Verwende `toolchain: "0.0.30"`, Package-Namen `blood_notes_website.site` und `blood_notes_website.island`, Entry `bw_call` für das Island. Füge die Abhängigkeiten mit dem Spec-Commit hinzu; Island `caps: []`.

- [ ] **Step 2: Fehlschlagende Tests schreiben**

Tests: `init(Props { german: true })` setzt deutsche Sprach/state-Felder; `draw` enthält `data-bw-island="blood_notes_website.island"`; Site-Test erwartet `/` und `/de/` ohne `/blood.js` und `/demo.js`.

- [ ] **Step 3: Rot bestätigen**

Run im Verzeichnis `website`:
```powershell
$env:BLOOD_TOOLCHAIN = 'local'
& "$env:TEMP\blood-web-win\toolchain\blood-0.0.30\bin\blood.exe" --db "$env:TEMP\blood-web-win\blood-notes-site-store" test --engine native
```
Expected: Exit 1 wegen noch nicht definierter Island-/Builder-Funktionen.

### Task 2: Island-Grundgerüst und statische Blood-Seiten

**Files:**
- Create: `website/island/island.blood`
- Create: `website/site/main.blood`
- Create: `website/site/styles.css`
- Modify: `website/island/island_tests.blood`
- Modify: `website/site/main_tests.blood`

**Interfaces:**
- Consumes: Task-1-Manifest und Tests.
- Produces: `Props { german: bool }`, `State`, `Msg`, `init`, `draw`, `on`, `listen`, `tick`, `app`, `bw_call`; Site-Builder `main` für `/` und `/de/`.

- [ ] **Step 1: Minimale App und Seite implementieren**

Implementiere den vorhandenen EN/DE-Inhalt als Blood-`View`, mit demselben `app()` für SSR und `View.mount`. Übernimm das vorhandene CSS und die lokalen Fonts; füge Canvas- und Pool-Platzhalter hinzu. Exportiere `bw_call` über `web.host.dispatch_bare`.

- [ ] **Step 2: Tests grün und Build prüfen**

Run `blood test --engine native` und anschließend `blood check --all-errors` mit dem lokalen Compiler. Expected: alle Tests bestanden, Check `ok`.

- [ ] **Step 3: Lokalen Wasm-/Site-Build erzeugen**

Baue `blood_notes_website.island.bw_call` nach `target/island.wasm` und den Builder nach `target/site-build.exe`; führe den Builder aus. Expected: `target/dist/index.html` und `target/dist/de/index.html` werden erzeugt.

### Task 3: Demo-Tippanimation vollständig in Blood

**Files:**
- Modify: `website/island/island.blood`
- Modify: `website/island/island_tests.blood`

**Interfaces:**
- Produces: `DemoState` mit aktueller Zeile, Zeichenposition, Phase und reduced-motion-Flag; `Msg.DemoFrame` und Timer-/Frame-Verarbeitung.

- [ ] **Step 1: Rote Tests für Demo-Zustands transitions**

Tests: 38-ms-Schritte erhöhen die Zeichenposition; nach 320 ms folgt die fertige HTML-/Markdown-Darstellung; reduced motion überspringt das Tippen; Umlaute und Markdown-Zeichen bleiben vollständig.

- [ ] **Step 2: Demo-State und Subscription implementieren**

Portiere `demo.js` als reine State-Maschine. Starte sie über `Subs.intersect` beim sichtbaren `.doc`; verwende Timer oder `Subs.animation_frame` für die 38-ms- und 320-ms-Phasen. Rendere den Cursor als vorhandenes `<em>`-Element.

- [ ] **Step 3: Tests grün**

Run `blood test --engine native`; Expected: Demo-Tests und alle bisherigen Tests bestanden.

### Task 4: Browser-Messungen und gemeinsame Animation-Subscriptions

**Files:**
- Modify: `website/island/island.blood`
- Modify: `website/island/island_tests.blood`

**Interfaces:**
- Produces: State für Viewport, Rects, Sichtbarkeit, Reduced Motion, Pointer und Scroll; `listen` mit `Subs.media`, `Subs.fonts_ready`, `Subs.resize`, `Subs.intersect`, `Subs.window_scroll`, `Subs.viewport`, `Subs.measured_all` und Root-`POINTER_MOVE`.

- [ ] **Step 1: Rote Tests für Event-Zustände**

Tests: Font-Ready löst Messung aus; Resize aktualisiert Maße; Scroll aktualisiert den Faden-Zielpunkt; Pointer-Move aktualisiert Position/Geschwindigkeit; fehlende Messwerte bleiben sicher auf Standardwerten.

- [ ] **Step 2: Subscriptions und Messungs-Calls implementieren**

Verwende `Cmds.measure`, `Cmds.measure_all` und `Cmds.measure_viewport` mit `Subs.measured`, `Subs.measured_all` und `Subs.viewport`. Pointer-Moves werden am Seiten-Root über `View.on(POINTER_MOVE)` empfangen.

- [ ] **Step 3: Tests grün**

Run `blood test --engine native`; Expected: alle Event- und Bestands-Tests bestanden.

### Task 5: Canvas-Faden, Titel-Tropfen und Becken in Blood/Wasm

**Files:**
- Create: `website/island/animation.blood`
- Create: `website/island/animation_tests.blood`
- Modify: `website/island/island.blood`
- Modify: `website/island/island_tests.blood`

**Interfaces:**
- Produces: Reine Animations- und Canvas-Funktionen in `animation.blood`; Integration über `tick`/`on` und `Cmds.canvas2d` für `.drips`, `.vein` und `.pool canvas`.

- [ ] **Step 1: Rote Tests für deterministische Animationsschritte**

Tests für festes `dt`: Tropfen/Tröpfchen und Faden-Zustand bleiben innerhalb der Canvas-Grenzen; Becken erzeugt Canvas-Befehle; reduced motion erzeugt keine Frames. Teste außerdem, dass die erzeugten `Canvas2d.to_vec()`-Puffer nicht leer sind.

- [ ] **Step 2: Physikalische Zustände und Canvas-Rendering portieren**

Portiere die drei Abschnitte von `blood.js` in `animation.blood`: Titel-Drips, Faden mit Knoten und Becken. Verwende `Canvas2d`-Befehle statt DOM-Canvas-Zugriffen; ein einfacher deterministischer PRNG im State ersetzt `Math.random` ohne neue Capability.

- [ ] **Step 3: Animationsloop integrieren**

Starte `Subs.animation_frame` nur bei aktiver Bewegung und sichtbaren Canvases. Rufe die Blood-Schrittfunktionen mit `FrameEvent.dt_ms` auf und sende die Puffer über `Cmds.canvas2d`. Beende den Loop bei reduced motion oder wenn alle Canvases unsichtbar sind.

- [ ] **Step 4: Tests grün und Check**

Run `blood test --engine native` und `blood check --all-errors`; Expected: alle Tests bestanden und Check `ok`.

### Task 6: Lokale Endprüfung ohne Veröffentlichung

**Files:**
- Modify: nur neue Website-Quelldateien und diesen Plan

- [ ] **Step 1: Neu bauen**

Baue Island, Builder und beide Seiten neu. Expected: `target/dist` enthält EN/DE-HTML, CSS, Fonts und Wasm; keine eigenen `blood.js`/`demo.js`-Referenzen.

- [ ] **Step 2: Lokale HTTP-Prüfung**

Starte einen separaten Preview-Server für `target/dist` und prüfe `/`, `/de/`, CSS, Fonts und Wasm mit HTTP 200. Erwartete Exit-Codes aller Blood-Checks: 0.

- [ ] **Step 3: Browser- und Diff-Abgleich**

Vergleiche beide Animationen und reduced motion im Browser, sofern ein separates Browser-Fenster verfügbar ist. Prüfe `git status`: keine Änderungen an `website/public`, Desktop-App oder fremden Dateien. Keine Veröffentlichung.
