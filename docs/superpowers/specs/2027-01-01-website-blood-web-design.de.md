# Blood-Notes-Website: vollständiges blood-web-Fundament

**Status:** Entwurf zur lokalen Freigabe, 2027-01-01  
**Ziel:** Die handgeschriebenen Dateien `website/public/blood.js` und `website/public/demo.js` durch eine vollständige blood-web/Wasm-Implementierung ersetzen. Beide Animationen bleiben erhalten: Canvas-Faden/Titel-Tropfen/Becken und die schreibende Markdown-Demo.

## Ausgangslage

- Die englische und deutsche Website sind derzeit statisches HTML mit CSS und zwei eigenen JavaScript-Dateien.
- Nginx liefert derzeit `website/public` aus; es gibt keinen Blood-Website-Build im Blood-Notes-Repo.
- blood-web ist auf Commit `3d09b9d3a2099c84f9745422fa05c2d1a091cdfa` gepinnt; Blood 0.0.30 ist lokal verfügbar.
- Die nötigen blood-web-APIs sind vorhanden: Canvas 2D, DOM-Messung, ResizeObserver, IntersectionObserver, Fonts, Scroll, Pointer und Animation Frames.
- Der Blood-Notes-Arbeitsstand enthält weitere fremde Änderungen. Diese werden nicht zurückgesetzt oder überschrieben.

## Ziele und Grenzen

- Englische und deutsche Seiten bleiben erhalten.
- Die Optik, die beiden Animationen und die reduced-motion-Verhalten bleiben erhalten.
- Es gibt im neuen Build keine eigenen `blood.js`- oder `demo.js`-Dateien und keine Script-Tags für sie mehr.
- blood-web-Framework-JavaScript als Runtime ist ausdrücklich akzeptiert; es geht um den Ersatz der eigenen JavaScript-Logik.
- Nur lokale Entwicklung und lokale Verifikation. Kein Commit, Push, Deployment, Nginx-/DNS-Änderung und keine Änderung an der bestehenden App.
- `website/public` bleibt während des Umbaus unverändert; der neue Build geht nach `website/target/dist`.

## Gewählter Ansatz

Ein separater Blood-Workspace unter `website/` erzeugt die Seiten und ein Wasm-Island. Ein Island umschließt den Seiteninhalt, damit Faden, Titel, Becken und Demo gemeinsam denselben State und denselben Animationsloop nutzen. Es sind keine Cross-Island-Nachrichten nötig.

Alternative 1: Das Desktop-Paket `blood_notes` zusätzlich für die Website verwenden. Das wird nicht gewählt, weil Desktop-FFI, UI-Abhängigkeiten und Website-Build sich vermischen würden.

Alternative 2: Nur statisches Blood-HTML/CSS ohne Wasm. Das wird nicht gewählt, weil beide Animationen vollständig erhalten bleiben sollen.

## Dateigrenzen

Neue Website-Dateien:

- `website/workspace.blood`
- `website/site/package.blood`, `website/site/main.blood`, `website/site/main_tests.blood`, `website/site/styles.css`
- `website/island/package.blood`, `website/island/island.blood`, `website/island/island_tests.blood`
- `website/island/animation.blood`, `website/island/animation_tests.blood`
- optional `website/.gitignore` für `target/`

Bestehende Dateien werden zunächst nur gelesen und als Referenz verwendet:

- `website/public/index.html`, `website/public/de/index.html`, `website/public/style.css`
- `website/public/fonts/*` und `website/public/blood.js`, `website/public/demo.js`

Nicht ändern: Desktop-App, `website/public`, `website/nginx.conf`, `website/compose.yaml` und fremde Arbeitsstand-Änderungen.

## Umsetzung und Tests

1. Zuerst rot: Tests für Sprach-Props, Animationszustände, Demo-Zeichenfortschritt und Canvas-Befehle.
2. Danach minimales blood-web-Island mit `init`/`draw`/`on`/`listen`/`tick` und `bw_call`-Export implementieren.
3. Die beiden Animationen in Blood mit `Canvas2d`, `Subs.animation_frame`, Messungs-, Resize-, Intersection-, Font-, Scroll- und Pointer-Subscriptions umsetzen.
4. Den statischen Site-Builder für `/` und `/de/` mit demselben Island und dem vorhandenen CSS/Fonts erstellen.
5. Wasm und statische Seiten lokal bauen; `blood check` und `blood test` ausführen.
6. Prüfen, dass die neuen HTML-Dateien keine alten Script-Tags enthalten und dass HTML, CSS, Fonts und Wasm lokal HTTP 200 liefern.
7. Browservergleich der beiden Animationen und reduced-motion manuell oder mit verfügbarem Browser durchführen.

## Risiken

- Der vollständige Port ist ein größerer Umbau als ein reiner Stylesheet-Austausch.
- Canvas- und DOM-Messungen sind asynchron; Font-Ready und Resize müssen korrekt behandelt werden.
- Die visuelle Parität beider Animationen muss im Browser bestätigt werden.
- blood-web erzeugt trotz fehlendem eigenem JavaScript Framework-Runtime-JavaScript.
