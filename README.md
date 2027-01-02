<p align="center">
  <a href="https://bloodnotes.app/"><img src="docs/images/banner.svg" alt="Blood Notes" width="100%"></a>
</p>

<p align="center">
  <a href="https://github.com/anomalyco/blood"><img src="https://img.shields.io/badge/Written_in-Blood-dc1f3a?style=flat-square&labelColor=141414" alt="Written in Blood"></a>
  <a href="https://github.com/exclude-barrier/blood-notes/actions/workflows/linux.yml"><img src="https://img.shields.io/github/actions/workflow/status/exclude-barrier/blood-notes/linux.yml?branch=main&style=flat-square&label=Linux%20build&labelColor=141414" alt="Linux build"></a>
  <img src="https://img.shields.io/badge/Windows_%7C_Linux-dc1f3a?style=flat-square" alt="Windows | Linux">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-dc1f3a?style=flat-square&labelColor=141414" alt="MIT license"></a>
</p>

<p align="center">
  <b>English</b> · <a href="README.de.md">Deutsch</a> · <a href="https://bloodnotes.app/">Website</a> · <a href="#build-and-run">Build</a> · <a href="#what-is-next">What is next</a>
</p>

<p align="center">A small native notes app, written in <a href="https://github.com/anomalyco/blood">Blood

![Blood Notes with a list of notes on the left and the open note on the right](docs/images/app-en.png)

## What it does

- **Keeps it simple:** a title, multi-line text and tags. The note you changed last is on top.
- **Finds notes as you type:** search covers titles, text and tags and ignores upper and lower case.
- **Looks after your text:** it asks before unsaved changes are lost, on Windows even at shutdown.
- **Makes a backup:** the previous state is kept as a `.bak` file before every save.
- **Never overwrites blindly:** if the file is damaged or another program changed it, saving is blocked.
- **Speaks two languages:** German when your system is German, English otherwise.

| Key | Action |
|---|---|
| `Ctrl+N` | New note |
| `Ctrl+S` | Save |
| `Esc` | Cancel a dialog |

## What is next

> [!NOTE]
> This is the design for version 0.2. It is **not in the app yet**.

![Design for version 0.2 with a red thread beside the text](docs/images/design-en.png)

- **Markdown in place:** text looks finished while you write. Only the paragraph with the cursor shows its symbols.
- **The red thread:** a line beside the text with a knot at every heading. A click jumps there.
- **Plain files:** one `.md` file per note that other programs can open too.
- **Autosave** and ready-made downloads.

The [design document](docs/superpowers/specs/2027-01-01-roter-faden-design.md) is in German.

## Build and run

There are no ready-made downloads yet, so you build the app yourself.

### Windows

You need Blood 0.0.30, LLVM/Clang with `lld-link`, the Visual Studio Build Tools and the Windows SDK. The versions we tested are listed in [docs/spike.md](docs/spike.md) (German).

```powershell
blood test
blood build --release blood_notes.main -o blood-notes.exe
.\blood-notes.exe
```

<details>
<summary><b>Linux</b></summary>

You need Blood 0.0.30, Clang 19 or newer, `wgpu-native` v29 in `/usr/local`, a Vulkan driver and a few development packages. [linux.yml](.github/workflows/linux.yml) installs all of them on Ubuntu 24.04 and builds the app on every change. On Linux the app has been tested only there, not yet by hand.

```sh
blood build --release blood_notes.main -o blood-notes
./blood-notes
```

</details>

## Data

Notes are stored in `%LOCALAPPDATA%\Blood-Notes\notes.json` on Windows and in `~/.local/share/blood-notes/notes.json` on Linux (or under `XDG_DATA_HOME`). Set the environment variable `BLOOD_NOTES_PATH` to use a different path.

Before every save, the previous state is copied to `notes.json.bak`. If the file cannot be read, the app starts empty and blocks saving so that nothing is overwritten. In that case close the app, repair `notes.json` or replace it with the `.bak` file, and start again.

## Limitations

- No autosave.
- Open the app only once if possible. If a second window or another program has changed the file, the app refuses to save instead of overwriting it.
- When Windows shuts down, restarts or signs out, Blood Notes holds it back if there are unsaved changes and asks whether to discard them. "Shut down anyway" can still end the app, and the unsaved draft is then lost. On Linux there is no such guard yet: signing out loses an unsaved draft.
- The text editor scrolls with the cursor, not with the mouse wheel. `Page Up`/`Page Down` are missing. Both are gaps in `ui` 0.1.0.
- Dates use the time zone offset at startup, also for notes from the other half of the year (daylight saving time).
- Blood is pre-alpha and lists Windows as experimental.

## License

[MIT](LICENSE). Blood Notes is an independent project and not part of Anomaly, the makers of the Blood language.
