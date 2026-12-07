<h1 align="center">sayn</h1>
<p align="center"><b>Subscriptions Are All You Need.</b></p>

sayn builds small Android and iOS apps for one person: you. Describe an app, or pick one on the Play
Store, and the coding agent you already pay for (Claude Code or Codex CLI) writes it, builds it and
installs it on your phone over USB. Everything runs on your laptop.

<p align="center"><img src="docs/screenshots/dashboard.png" alt="The sayn dashboard: a list of generated apps with their status, what they use and what the original charges." width="900"></p>
<p align="center"><sub>The dashboard: every app, its status and what it uses.</sub></p>

## Why

I use CapCut for video editing. It adds watermarks, and to remove them and unlock most of the
features I need, I have to buy premium. But I already pay for Codex and Claude. Most premium utility
apps don't depend on their own database or servers, so a coding agent can write a version of them
for me. sayn does that and installs it on my phone. 90% of the apps I use are now created by me.

The apps are for my own use. Nothing here is meant for publishing or selling.

## Examples

Four apps and a game built with sayn. Canvas and Plant Identifier are the screenshots sayn takes on
the device after installing. The other three are the same apps in the dashboard's browser preview;
the books in Reader and the numbers in GymBro are sample data.

<table>
  <tr>
    <td width="260"><img src="docs/screenshots/reader-bookshelf.png" alt="Reader: a continue-reading card and a shelf of ten books, each with a drawn cover and a progress bar" width="240"></td>
    <td width="600">
      <h3>Reader</h3>
      A PDF reader for a tablet, with brightness, background and reading settings, and a
      vocabulary list for looked-up words. The library is a bookshelf: every PDF gets a cover drawn
      from its name, and the last book you read sits on top.
      <br><br>
      It started from this request, typed into the dashboard as is:
      <blockquote>I want to develop an app that I can use to upload my PDF and is like a reader app,
      meaning the reading experience is as close to real one as possible.</blockquote>
    </td>
  </tr>
  <tr>
    <td width="600">
      <h3>Canvas</h3>
      A stylus notebook with folders. It can also send a page to AI and get a PDF back.
    </td>
    <td width="260"><img src="docs/screenshots/canvas.png" alt="Canvas: notebooks, folders and the new notebook sheet" width="240"></td>
  </tr>
  <tr>
    <td width="260"><img src="docs/screenshots/plant-identifier.png" alt="Plant Identifier: take a photo or choose one, diagnose a sick plant, garden, chat and reminders" width="200"></td>
    <td width="600">
      <h3>Plant Identifier</h3>
      Made from a paid plant app on the Play Store: take a photo, get the plant's name and care
      guide, and find out what is wrong with a sick one. The one requested change was a chat for
      follow-up questions. Identifying uses an OpenAI key.
    </td>
  </tr>
  <tr>
    <td width="600">
      <h3>GymBro</h3>
      A gym log that reads sleep and Body Battery from a Garmin watch and says whether today is a
      good day to train. It has an exercise library with pictures, builds a warm-up and stretches
      around the workout, and an AI coach that reviews the last seven days and plans the next
      sessions.
    </td>
    <td width="260"><img src="docs/screenshots/gymbro-today.png" alt="GymBro: a training-day score of 91 with sleep, Body Battery, resting heart rate and HRV, a Start workout button and an Analyse my routine button" width="200"></td>
  </tr>
  <tr>
    <td width="260"><img src="docs/screenshots/horde-surge-play.png" alt="Horde Surge: a cannon fires a blue crowd through multiplier gates at a red castle" width="200"></td>
    <td width="600">
      <h3>Horde Surge</h3>
      A game made from a Play Store crowd game: fire a crowd through gates that multiply it and
      bring down the castle at the end of the road. It has a level map with boss levels and an
      armory for upgrades, with its own name and art, no ads and no paid currency.
    </td>
  </tr>
</table>

## How you use it

- **Make my own version.** Browse the Play Store's top charts or search for an app, pick it and write
  what you want different ("no account, add auto-captions, drop the templates"). The agent builds
  your version from the listing and screenshots. Names, branding, assets and code are never copied.
- **Describe it.** No original needed: one paragraph in the dashboard is enough. You can attach
  pictures to show how it should look.
- **Change it any time.** Every app has a box for the next change. The agent edits the code, and the
  app rebuilds and reinstalls in place. Each change is a git commit inside the app folder.
- **Make it closer to the original.** For an app made from a Play Store listing, the agent can study
  the real APK with [REA](https://github.com/morluto/rea), read about the app online and, if you
  agree, look at the original on your phone, then revise your version. This takes a while.
- **Games** are off until you turn them on in the dashboard (about 300 MB of extra tools).

Before coding, the agent decides whether the app needs AI, for example for captions or summaries. If
it does, sayn tells you why and asks before giving the app one of the API keys (OpenAI, Anthropic or
Gemini) you saved in Settings. Otherwise the app gets no key at all.

## How it works

```
 dashboard (Vite + React)  ──HTTP/SSE──▶  backend (FastAPI)
                                              │
            1. copy template/ → ~/vibeapping/apps/<id>   (Expo SDK 58, expo-router, TypeScript)
            2. codex exec  |  claude -p      with the create / revise / fix prompt
            3. tsc → expo prebuild → gradlew assembleRelease (Android) or pod install → xcodebuild (iOS)
            4. adb (Android) or devicectl / simctl (iOS) → install → launch
```

When the build fails, the agent gets the end of the build log and tries again, up to five times.

Android release builds are signed with a keystore generated once on your machine, so apps stay
installed, update in place and look like any other app. They all get the launcher label `my:<name>`,
so typing `my:` in the phone's app search lists everything sayn made. Each app is a normal Expo
project and a normal git repository: open it in any editor or keep changing it from the dashboard.

sayn is free, has no account and no server of its own. What leaves your laptop is the conversation
your agent already has with its provider, the Play Store pages you browse, and whatever calls the
apps you build make.

## Quick start

You need:

- Windows x64, macOS (Apple silicon or Intel) or Linux x64
- [Node 22.13+, 24.3+, or 26+](https://nodejs.org)
- An Android phone with USB debugging on, or an iPhone/iPad and a Mac
- At least one coding agent, signed in:

```bash
npm i -g @openai/codex && codex login                      # Codex CLI (ChatGPT plan)
npm i -g @anthropic-ai/claude-code && claude auth login     # and/or Claude Code (Claude plan)
```

The setup script installs the rest per user, without admin rights: JDK 17, the Android SDK, `uv` +
Python 3.12, npm dependencies, a release keystore and the JADX jar REA uses. Re-run it any time.

**Windows**

```powershell
git clone https://github.com/Ersho/sayn.git
cd sayn
powershell -ExecutionPolicy Bypass -File scripts\setup.ps1     # or double-click scripts\setup.bat
scripts\dev.ps1                                               # in a new terminal; or scripts\dev.bat
```

Windows needs long paths enabled once; the script prints the exact admin command if they are not.

**macOS / Linux**

```bash
git clone https://github.com/Ersho/sayn.git
cd sayn
bash scripts/setup.sh
bash scripts/dev.sh
```

- Apple silicon: the Android build tools need Rosetta 2
  (`softwareupdate --install-rosetta --agree-to-license`). Without it, setup skips Android.
- A Mac that only builds iPhone/iPad apps: `bash scripts/setup.sh --no-android`.
- An existing Android SDK: set `ANDROID_HOME` before setup. Homebrew and Android Studio are not
  required.
- Linux: if `adb devices` does not list your phone, install the udev rules
  (`android-sdk-platform-tools-common` on Debian/Ubuntu) and replug it.

Unlock the phone, accept its USB debugging prompt, open <http://localhost:5173> and create your
first app. The first Android build downloads Gradle and compiles the native code (about 10 minutes);
after that an app takes 5 to 7 minutes end to end, most of it in Gradle.

iPhone and iPad need a few more steps (Xcode, CocoaPods, an Apple account, Developer Mode). They
are in [docs/ios.md](docs/ios.md), and the dashboard shows the same checklist under Settings.

## Change how apps are built

The agent reads [template/AGENTS.md](template/AGENTS.md) inside every generated app. It is a plain
text file; edit it and the next app follows your rules. A piece of it:

```markdown
## Requirements

- Persist data locally (`@react-native-async-storage/async-storage` or `expo-sqlite`). The app
  works without internet, except for the AI keys and the online data service the task prompt names.
- No placeholder screens. Implement what was asked, end to end.
- Build a full app someone uses every day, not a demo: every listed feature works with real depth
  (search, filters, edit and delete, sensible defaults).
```

The rest lives in three places:

- [template/](template) is the Expo project every app starts from.
- [backend/vibe/codex.py](backend/vibe/codex.py) holds the create, revise and fix prompts, shared
  by both agents.
- [games/GAMES.md](games/GAMES.md) is the same kind of file for games.

| Setting | Where |
|---|---|
| Generated apps, keystore, config, caches | `~/vibeapping/` (`%USERPROFILE%\vibeapping` on Windows) |
| Codex model | `VIBE_CODEX_MODEL` (default `gpt-5.6-sol`; the Codex config default is not available on ChatGPT plans) |
| Claude model | `VIBE_CLAUDE_MODEL` (default: the CLI's own default) |
| iOS signing team | Settings → iPhone and iPad signing, or `VIBE_IOS_TEAM` |
| API keys for generated apps | Settings tab, stored in `~/vibeapping/keys.json` |

[AGENTS.md](AGENTS.md) is the detailed guide to this code base: request flow, exact agent
invocations, pinned versions and the Windows pitfalls.

## Limitations

- **It suits apps that live on the phone.** Readers, trackers, notebooks, editors, small AI tools.
  An app whose value is other people or its own servers (social, marketplaces, sync between
  devices) will not come out of this.
- **It is slow.** 5 to 7 minutes per build after the first one, and each change is another build.
  Games take 30 to 60 minutes, and the ones I made were too easy to stay interesting.
- **Setup is heavy.** It downloads a JDK, the Android SDK and Python tooling, and Windows needs one
  admin command for long paths.
- **The agent runs on your laptop as you.** Codex runs in its workspace sandbox with network
  access. Claude Code runs with file edits and shell commands approved automatically, inside the
  app folder but without an OS sandbox.
- **AI keys end up inside the app.** An app that uses AI carries your API key in its bundle. That
  is fine on your own phone and a reason not to hand the APK to anyone.
- **The Play Store parts are unofficial.** Browsing uses a scraper that breaks when Google changes
  its pages, and the APK for "closer to the original" comes from a third-party mirror.
- **iPhone needs a Mac,** and installs signed with a free Apple account stop working after seven
  days until you rebuild.
- **Android builds are arm64 only,** about 31 MB each.
- **Using your Claude or ChatGPT plan for AI inside the apps** is not built yet. Today that needs
  an API key.
- **No test suite.** "It builds and installs" is the only check.

## Built on

[Expo](https://expo.dev) · [Codex CLI](https://github.com/openai/codex) · [Claude Code](https://github.com/anthropics/claude-code) ·
[REA](https://github.com/morluto/rea) + [jadx-headless-mcp](https://github.com/1013503897/jadx-headless-mcp) ·
[google-play-scraper](https://github.com/facundoolano/google-play-scraper) · [adbutils](https://github.com/openatx/adbutils) · FastAPI · Vite

## License

MIT, see [LICENSE](LICENSE).
