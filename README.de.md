<p align="center">
  <a href="https://bloodnotes.app/de/"><img src="docs/images/banner.de.svg" alt="Blood Notes" width="100%"></a>
</p>

<p align="center">
  <a href="https://github.com/anomalyco/blood"><img src="https://img.shields.io/badge/Written_in-Blood-dc1f3a?style=flat-square&labelColor=141414" alt="Written in Blood"></a>
  <a href="https://github.com/exclude-barrier/blood-notes/actions/workflows/linux.yml"><img src="https://img.shields.io/github/actions/workflow/status/exclude-barrier/blood-notes/linux.yml?branch=main&style=flat-square&label=Linux%20build&labelColor=141414" alt="Linux build"></a>
  <img src="https://img.shields.io/badge/Windows_%7C_Linux-dc1f3a?style=flat-square" alt="Windows | Linux">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-dc1f3a?style=flat-square&labelColor=141414" alt="MIT license"></a>
</p>

<p align="center">
  <a href="README.md">English</a> · <b>Deutsch</b> · <a href="https://bloodnotes.app/de/">Website</a> · <a href="#bauen-und-starten">Bauen</a> · <a href="#wie-es-weitergeht">Wie es weitergeht</a>
</p>

<p align="center">Eine kleine native Notizen-App, geschrieben in <a href="https://github.com/anomalyco/blood">Blood</a>.<br>Ein Programm, keine Browser-Engine, kein Konto, keine Cloud.</p>

![Blood Notes mit der Notizliste links und der geöffneten Notiz rechts](docs/images/app-de.png)

## Was die App kann

- **Bleibt einfach:** Titel, mehrzeiliger Text und Tags. Die zuletzt geänderte Notiz steht oben.
- **Findet beim Tippen:** Die Suche umfasst Titel, Text und Tags und ignoriert Groß- und Kleinschreibung.
- **Passt auf deinen Text auf:** Sie fragt, bevor ungespeicherte Änderungen verloren gehen, unter Windows auch beim Herunterfahren.
- **Legt eine Sicherung an:** Vor jedem Speichern bleibt der vorige Stand als `.bak`-Datei erhalten.
- **Überschreibt nichts blind:** Ist die Datei beschädigt oder von einem anderen Programm geändert, wird das Speichern gesperrt.
- **Spricht zwei Sprachen:** Deutsch bei deutscher Systemsprache, sonst Englisch.

| Taste | Aktion |
|---|---|
| `Strg+N` | Neue Notiz |
| `Strg+S` | Speichern |
| `Esc` | Dialog abbrechen |

## Wie es weitergeht

> [!NOTE]
> Das ist der Entwurf für Version 0.2. Er ist **noch nicht in der App**.

![Entwurf für Version 0.2 mit rotem Faden neben dem Text](docs/images/design-de.png)

- **Markdown direkt im Text:** Der Text sieht schon beim Schreiben fertig aus. Nur der Absatz mit dem Cursor zeigt seine Zeichen.
- **Der rote Faden:** eine Linie neben dem Text mit einem Knoten an jeder Überschrift. Ein Klick springt dorthin.
- **Normale Dateien:** eine `.md`-Datei je Notiz, die auch andere Programme öffnen.
- **Automatisches Speichern** und fertige Downloads.

Mehr steht im [Entwurf](docs/superpowers/specs/2027-01-01-roter-faden-design.md).

## Bauen und starten

Fertige Downloads gibt es noch nicht, du baust die App also selbst.

### Windows

Voraussetzungen: Blood 0.0.30, LLVM/Clang mit `lld-link`, Visual Studio Build Tools und Windows SDK. Die geprüften Versionen stehen in [docs/spike.md](docs/spike.md).

```powershell
blood test
blood build --release blood_notes.main -o blood-notes.exe
.\blood-notes.exe
```

<details>
<summary><b>Linux</b></summary>

Voraussetzungen: Blood 0.0.30, Clang 19 oder neuer, `wgpu-native` v29 in `/usr/local`, ein Vulkan-Treiber und einige Entwicklungspakete. [linux.yml](.github/workflows/linux.yml) installiert alles auf Ubuntu 24.04 und baut die App bei jeder Änderung. Nur dort ist sie unter Linux getestet, noch nicht von Hand.

```sh
blood build --release blood_notes.main -o blood-notes
./blood-notes
```

</details>

## Daten

Die Notizen liegen unter Windows in `%LOCALAPPDATA%\Blood-Notes\notes.json` und unter Linux in `~/.local/share/blood-notes/notes.json` (oder unter `XDG_DATA_HOME`). Die Umgebungsvariable `BLOOD_NOTES_PATH` legt einen anderen Pfad fest.

Vor jedem Speichern wird der vorige Stand nach `notes.json.bak` kopiert. Ist die Datei nicht lesbar, startet die App leer und sperrt das Speichern, damit nichts überschrieben wird. Dann die App schließen, `notes.json` reparieren oder durch die `.bak` ersetzen und neu starten.

## Grenzen

- Kein automatisches Speichern.
- Die App am besten nur einmal öffnen. Hat ein zweites Fenster oder ein anderes Programm die Datei geändert, verweigert die App das Speichern, statt sie zu überschreiben.
- Beim Herunterfahren, Neustarten oder Abmelden hält Blood Notes das Sitzungsende bei ungespeicherten Änderungen an und zeigt die Verwerfen-Rückfrage. Mit „Trotzdem herunterfahren“ kann Windows die App dennoch beenden; der ungespeicherte Entwurf geht dann verloren. Unter Linux fehlt dieser Schutz noch: Beim Abmelden geht ein ungespeicherter Entwurf verloren.
- Der Texteditor scrollt mit dem Cursor, nicht mit dem Mausrad. `Bild auf`/`Bild ab` fehlen. Beides ist eine Lücke in `ui` 0.1.0.
- Datumsangaben nutzen die beim Start gültige Zeitzone, auch für Notizen aus der anderen Hälfte des Jahres (Sommer-/Winterzeit).
- Blood ist pre-alpha, Windows wird dort als experimentell geführt.

## Lizenz

[MIT](LICENSE). Blood Notes ist ein unabhängiges Projekt und gehört nicht zu Anomaly, den Entwicklern der Sprache Blood.
