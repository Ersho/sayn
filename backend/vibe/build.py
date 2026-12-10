"""Typecheck, prebuild and compile with Gradle or Xcode, with an agent fix loop."""
import json
import os
import plistlib
import re
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Callable

from . import claude, codex, devices, games, icons, ios, memory, playstore, settings, workspace

MAX_FIX_ROUNDS = 5
ERROR_TAIL = 200
WIN = os.name == "nt"
NPX = "npx.cmd" if WIN else "npx"
Emit = Callable[[str, str], None]


def apk_path(app: Path) -> Path:
    return app / "android" / "app" / "build" / "outputs" / "apk" / "release" / "app-release.apk"


def artifact_path(app: Path) -> Path:
    vibe = workspace.read_vibe(app.name)
    if vibe.get("platform", "android") == "android":
        return apk_path(app)
    sdk = "iphonesimulator" if vibe.get("ios_target") == "simulator" else "iphoneos"
    products = app / "ios" / "build" / "Build" / "Products" / f"Release-{sdk}"
    return next(products.glob("*.app"), products / "app.app")


def _run(app: Path, args: list[str], emit: Emit, cwd: Path | None = None) -> tuple[int, list[str]]:
    emit("build", "$ " + " ".join(args))
    proc = workspace.popen(app, args, cwd=cwd or app, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, encoding="utf-8", errors="replace", bufsize=1)
    lines: list[str] = []
    for line in proc.stdout:
        line = line.rstrip()
        if not line or "NO_COLOR" in line or "trace-warnings" in line:
            continue
        lines.append(line)
        emit("build", line)
    proc.wait()
    return proc.returncode, lines


def _launcher_label(name: str) -> str:
    """Launcher label "my <name>" (space, no colon) so searching either "my" or the app name matches."""
    clean = re.sub(r"^my[:\s]+", "", name.strip(), flags=re.I) or "App"
    return f"my {clean}"


def build(app: Path, emit: Emit) -> str | None:
    """Return None on success, else the error tail."""
    code, out = _run(app, [NPX, "tsc", "--noEmit"], emit)
    if code != 0:
        return "tsc --noEmit failed:\n" + "\n".join(out[-ERROR_TAIL:])

    icons.ensure(app, emit)

    if workspace.read_vibe(app.name).get("platform", "android") == "ios":
        return _build_ios(app, emit)

    code, out = _run(app, [NPX, "expo", "prebuild", "--platform", "android", "--no-install"], emit)
    if code != 0:
        return "expo prebuild failed:\n" + "\n".join(out[-ERROR_TAIL:])

    # Launcher label "my <name>" so typing either "my" or the app's name finds it in phone app search.
    strings = app / "android" / "app" / "src" / "main" / "res" / "values" / "strings.xml"
    label = (_launcher_label(workspace.read_vibe(app.name)["name"])
             .replace("&", "&amp;").replace("<", "&lt;").replace("'", "\\'").replace('"', '\\"'))
    strings.write_text(re.sub(r'(<string name="app_name">).*?(</string>)', lambda m: m[1] + label + m[2],
                              strings.read_text("utf-8")), "utf-8")

    cfg = workspace.config()
    sdk = os.environ["ANDROID_HOME"].replace("\\", "/")
    android = app / "android"
    (android / "local.properties").write_text(f"sdk.dir={sdk}\ncmake.dir={sdk}/cmake/4.1.2\n", "ascii")
    props = android / "gradle.properties"
    text = re.sub(r"^(VIBE_|reactNativeArchitectures).*\n?", "", props.read_text("utf-8"), flags=re.M)
    keystore = cfg["keystore"].replace("\\", "/")
    props.write_text(
        text.rstrip("\n") + "\nreactNativeArchitectures=arm64-v8a\n"  # phones only; halves native compile time
        f"VIBE_KEYSTORE={keystore}\nVIBE_ALIAS={cfg['alias']}\nVIBE_PASSWORD={cfg['password']}\n", "utf-8")

    code, out = _run(app, [str(android / ("gradlew.bat" if WIN else "gradlew")), "assembleRelease"], emit, cwd=android)
    if code != 0 or not apk_path(app).exists():
        return "gradlew assembleRelease failed:\n" + "\n".join(out[-ERROR_TAIL:])
    return None


def _build_ios(app: Path, emit: Emit) -> str | None:
    if not ios.available():
        return "iOS builds require macOS with full Xcode selected (xcode-select)."
    if not shutil.which("pod"):
        return "CocoaPods is required for iOS builds. Install it, then restart sayn."
    vibe = workspace.read_vibe(app.name)
    simulator = vibe.get("ios_target") == "simulator"
    team = ios.team()
    if not simulator and not team:
        return "Choose your Apple signing team in Settings before building for an iPhone or iPad."
    code, out = _run(app, [NPX, "expo", "prebuild", "--platform", "ios", "--no-install"], emit)
    if code:
        return "expo prebuild failed:\n" + "\n".join(out[-ERROR_TAIL:])
    native = app / "ios"
    # Generated native files can be recreated on the next prebuild.
    for info in native.glob("*/Info.plist"):
        data = plistlib.loads(info.read_bytes())
        data["CFBundleDisplayName"] = _launcher_label(vibe["name"])
        info.write_bytes(plistlib.dumps(data))
    code, out = _run(app, ["pod", "install"], emit, cwd=native)
    if code:
        return "pod install failed:\n" + "\n".join(out[-ERROR_TAIL:])
    project = next(native.glob("*.xcworkspace"), None)
    if project is None:
        return "CocoaPods did not create an Xcode workspace."
    device = vibe.get("ios_device", "")
    destination = f"id={device}" if device else ("generic/platform=iOS Simulator" if simulator else "generic/platform=iOS")
    args = ["xcodebuild", "-quiet", "-workspace", str(project), "-scheme", project.stem,
            "-configuration", "Release", "-sdk", "iphonesimulator" if simulator else "iphoneos",
            "-destination", destination, "-derivedDataPath", str(native / "build")]
    if simulator:
        args += ["CODE_SIGNING_ALLOWED=NO"]
    else:
        args += [f"DEVELOPMENT_TEAM={team}", "CODE_SIGN_STYLE=Automatic",
                 "-allowProvisioningUpdates", "-allowProvisioningDeviceRegistration"]
    code, out = _run(app, [*args, "build"], emit, cwd=native)
    if code or not artifact_path(app).exists():
        return "xcodebuild failed:\n" + "\n".join(out[-ERROR_TAIL:])
    return None


def export_preview(app: Path, emit: Emit) -> None:
    """Best-effort browser preview: `expo export --platform web` into dist/, served by the API at /apps/<id>/preview/."""
    app_json = app / "app.json"
    original = app_json.read_text("utf-8")
    data = json.loads(original.lstrip("﻿"))
    data["expo"].setdefault("experiments", {})["baseUrl"] = f"/apps/{app.name}/preview"
    try:
        app_json.write_text(json.dumps(data, indent=2), "utf-8")
        shutil.rmtree(app / "dist", ignore_errors=True)
        code, _ = _run(app, [NPX, "expo", "export", "--platform", "web"], emit)
        if code != 0:
            emit("build", "web preview failed, continuing without it")
    finally:
        app_json.write_text(original, "utf-8")


def runner(agent: str):
    return claude if agent == "claude" else codex


def start(job: Callable, app_id: str, *args) -> None:
    """Run pipeline() or revise() in the background; registered first so a Cancel right away still finds it."""
    workspace.JOBS.add(app_id)
    threading.Thread(target=job, args=(app_id, *args), daemon=True).start()


def pipeline(app_id: str, request: str, emit: Emit, agent: str = "codex", name: str = "",
             inspiration: dict | None = None) -> None:
    """Create with the chosen agent, then build/fix until the artifact exists. Writes status.json as it goes.

    inspiration = {"app_id": <Play Store package>, "apk": bool, "reviews": bool}: the listing (and APK) is saved to
    inspiration/ first and the create prompt tells the agent to build its own version of that app.
    The check also lists the app's features (the plan); the user may stop to review them before the code is written."""
    game = workspace.read_vibe(app_id).get("game", False)

    def prompt(info: dict | None, plan: dict | None) -> str:
        given = (plan or {}).get("name") or name
        return codex.CREATE.format(request=request, inspiration=codex.inspiration_block(info, game),
                                   references=codex.references_block(workspace.app_dir(app_id)),
                                   features=codex.features_block((plan or {}).get("features", [])),
                                   naming=codex.NAME_GIVEN.format(name=given) if given
                                   else codex.GAME_NAME_PICK if game else codex.NAME_PICK) + (codex.GAME if game else "")

    check = (codex.GAME_CHECK.format(request=request, plan=codex.plan_ask(bool(name), game=True)) if game else
             codex.AI_CHECK.format(what=codex.AI_CHECK_CREATE, request=request, plan=codex.plan_ask(bool(name))))
    _job(app_id, emit, agent, prompt, "create", after=lambda message: _apply_name(app_id, message),
         ai_check=check, inspiration=inspiration)


def revise(app_id: str, request: str, emit: Emit) -> None:
    """Change an existing app with the agent that wrote it, bump the patch version, rebuild."""
    vibe = workspace.read_vibe(app_id)
    game = vibe.get("game", False)
    _job(app_id, emit, vibe.get("agent", "codex"), lambda _, __: codex.REVISE.format(
             request=request, references=codex.references_block(workspace.app_dir(app_id))) + (codex.GAME if game else ""),
         f"revise: {request[:60]}", after=lambda _: _bump_version(app_id),
         ai_check="" if game else codex.AI_CHECK.format(what=codex.AI_CHECK_REVISE, request=request, plan=""))


def closer(app_id: str, emit: Emit) -> None:
    """"Make it closer to the original": study the original deeply (_study), then revise the app from the spec."""
    vibe = workspace.read_vibe(app_id)
    title = vibe["inspiration"]["title"]
    game = vibe.get("game", False)
    _job(app_id, emit, vibe.get("agent", "codex"),
         lambda info, _: codex.closer_prompt(info or vibe["inspiration"], workspace.app_dir(app_id)) + (codex.GAME if game else ""),
         "closer to the original", after=lambda _: _bump_version(app_id),
         ai_check="" if game else codex.AI_CHECK.format(
             what=codex.AI_CHECK_REVISE, plan="", request=f'Make it closer to the original app "{title}": its screens, flows and features.'),
         study=True)


def _review(app_id: str, plan: dict, status: Callable) -> dict:
    """Wait in "reviewing" until the user confirms the features (POST /apps/{id}/plan)."""
    status("reviewing", plan=plan)
    while app_id not in workspace.PLANS:
        workspace.check_cancelled(app_id)
        time.sleep(0.5)
    workspace.HOLDS.discard(app_id)
    return workspace.PLANS.pop(app_id)


def _check(app_id: str, ai_check: str, run: Callable, status: Callable, emit: Emit) -> tuple[str | None, str, str]:
    """(AI key the app gets or None, free online data service or "", the agent's whole answer). Asks the user
    (status "waiting") only when the app needs AI.

    The agent judges the request first (AI_CHECK). vibe.json "ai" holds the AI answer: a provider id, or false; an
    app that already uses AI keeps its key. vibe.json "online" names the data service; a revision keeps the old one."""
    app = workspace.app_dir(app_id)
    vibe = workspace.read_vibe(app_id)
    used = settings.used_providers(app)  # older apps got keys before vibe.json recorded the answer
    current = vibe.get("ai") or (used[0] if used and "ai" not in vibe else None)
    game = vibe.get("game", False)
    if game and not ai_check:  # revising a game: games never get a key or a data service, nothing to ask
        return None, "", ""
    status("checking")
    listing = app / "inspiration" / "listing.md"  # an inspired app's request is one line; its features are here
    if listing.exists():
        spec = app / "inspiration" / "spec.md"  # written by the studying step
        ai_check += (codex.GAME_CHECK_LISTING if game else codex.AI_CHECK_LISTING).format(
            listing=listing.read_text("utf-8")[:6000] + ("\n\n" + spec.read_text("utf-8")[:6000] if spec.exists() else ""))
    answer = run(app, ai_check, emit)
    if game:  # the game check only lists the features
        workspace.update_vibe(app_id, ai=False)
        return None, "", answer
    need, wanted, why, online = codex.parse_ai_check(answer)
    online = online or vibe.get("online", "")
    if online:
        emit("build", f"online data: {online}")
        workspace.update_vibe(app_id, online=online)
    if current and settings.pick(current) == current:
        workspace.update_vibe(app_id, ai=current)
        return current, online, answer
    if current:
        need, wanted, why = True, current, "to keep its AI features working (its key is no longer saved)"
    elif not need:
        workspace.update_vibe(app_id, ai=False)
        return None, online, answer
    provider = settings.pick(wanted) if _ask(app_id, status, kind="ai", why=why, provider=wanted) else None
    emit("build", f"AI: {provider or 'not used'}")
    workspace.update_vibe(app_id, ai=provider or False)
    return provider, online, answer


def _ask(app_id: str, status: Callable, **question) -> bool:
    """Wait in "waiting" until the user answers (POST /apps/{id}/answer). question["kind"] is "ai", "explore" or "login"."""
    status("waiting", question=question)
    while app_id not in workspace.ANSWERS:
        workspace.check_cancelled(app_id)
        time.sleep(0.5)
    return workspace.ANSWERS.pop(app_id)


PHONE_TOOL = Path(__file__).with_name("phone.py")
MAX_LOGIN_ROUNDS = 2


def _study(app_id: str, info: dict, run: Callable, status: Callable, emit: Emit) -> None:
    """Write inspiration/spec.md from the listing, screenshots, APK (REA) and the web. When the agent still misses
    something and an Android phone is connected, the user may let it look through the original on that phone; when a
    sign-in stops it there, the user may sign in on the phone themselves and let it carry on. Every part is optional:
    a failure is logged and the job continues with what it has."""
    app = workspace.app_dir(app_id)
    status("studying")
    shutil.rmtree(app / "inspiration" / "screens", ignore_errors=True)  # from an earlier study
    try:
        missing = codex.parse_missing(run(app, codex.study_prompt(info, app), emit, mcp=True, web=True,
                                          images=codex.references(app)))
    except Exception as e:  # noqa: BLE001
        workspace.check_cancelled(app_id)
        emit("build", f"studying the original failed, continuing with the listing: {e}")
        return
    if not missing:
        return
    emit("build", "still unclear: " + "; ".join(missing))
    phone = next((d for d in devices.list_devices() if d["platform"] == "android" and d["state"] == "device"), None)
    if not phone:
        emit("build", "no Android phone connected, so the original is not tried on a phone")
        return
    serial, package = phone["serial"], info["appId"]
    had = package in devices.installed_packages(serial)
    device = phone["name"] or phone["model"] or "phone"
    if not _ask(app_id, status, kind="explore", missing=missing, device=device, installed=had, title=info["title"]):
        return
    status("exploring")
    config = app / "inspiration" / "phone.json"  # read by phone.py
    ours = False  # installed by this step, so removed again afterwards
    try:
        if not had:
            emit("build", f"installing {info['title']} on {device} for a look")
            devices.install(serial, app / "inspiration" / "app.apk", playstore.splits(app))
            ours = True
        devices.launch(serial, package)
        time.sleep(3)
        config.write_text(json.dumps({"serial": serial, "package": package}), "utf-8")
        tool = f'"{sys.executable}" "{PHONE_TOOL}"'
        prompt = codex.explore_prompt(info, missing, tool)
        for round_ in range(MAX_LOGIN_ROUNDS + 1):
            login = codex.parse_login(run(app, prompt, emit, web=True))
            if not login or round_ == MAX_LOGIN_ROUNDS:
                break
            emit("build", f"sign-in needed: {login}")
            if not _ask(app_id, status, kind="login", what=login, device=device, title=info["title"]):
                break
            status("exploring")
            prompt = codex.explore_prompt(info, missing, tool) + codex.EXPLORE_SIGNED_IN
    except Exception as e:  # noqa: BLE001
        workspace.check_cancelled(app_id)
        emit("build", f"looking at the original on the phone failed, continuing without it: {e}")
    finally:
        config.unlink(missing_ok=True)
        if ours:  # put the phone back the way it was
            try:
                devices.uninstall(serial, package)
                emit("build", f"removed {info['title']} from {device} again")
            except Exception as e:  # noqa: BLE001
                emit("build", f"could not remove {info['title']} from {device}: {e}")


def _job(app_id: str, emit: Emit, agent: str, prompt: Callable[[dict | None, dict | None], str], commit: str,
         after: Callable[[str], None], ai_check: str, inspiration: dict | None = None, study: bool = False) -> None:
    app = workspace.app_dir(app_id)
    agent_run = runner(agent).run

    def run(app, prompt, emit, mcp=False, images=[], web=False):
        def on_event(kind: str, text: str):
            if kind == "model":  # the model the agent CLI reports; shown in the dashboard
                workspace.update_vibe(app_id, model=text)
                emit("codex", f"model: {text}")
            else:
                emit(kind, text)
        vibe = workspace.read_vibe(app_id)
        target = vibe.get("platform", "android")
        prompt += f"\nTarget platform: {target}. Keep native APIs and permission declarations correct for this platform."
        return agent_run(app, prompt, on_event, mcp=mcp, images=images, web=web)

    def status(s: str, **extra):
        workspace.check_cancelled(app_id)
        workspace.write_status(app_id, s, **extra)
        emit("status", s)

    before = workspace.head(app)
    game = workspace.read_vibe(app_id).get("game", False)
    try:
        status("preparing")
        workspace.install_node_modules(app)
        memory.sync_app(app)  # keep existing apps' AGENTS.md up to date with latest taste & personal rules on revise
        if game:
            new = [k["label"] for k in games.kit() if not k["ready"]]
            status("equipping", installing=new)  # the dashboard tells the user what is downloaded for the first time
            games.ensure_skills(emit)  # normally there already: "Turn on games" downloads them
            tester = games.ensure_tester(emit)
            games.add_kit(app, lambda args, cwd: _run(app, args, emit, cwd=cwd), emit, tester)
            if subprocess.run(["git", "status", "--porcelain"], cwd=app, capture_output=True, text=True).stdout.strip():
                workspace.commit(app, "sayn: game kit")
            before = workspace.head(app)  # a hold or a cancel rolls back to here and keeps the kit
        info = None
        if inspiration:
            status("inspiring")
            info = playstore.save_inspiration(app, inspiration["app_id"], inspiration["apk"], inspiration["reviews"], emit)
            workspace.update_vibe(app_id, inspiration=info)
        if study:  # "Make it closer to the original"
            status("inspiring")
            info = playstore.ensure_apk(app, workspace.read_vibe(app_id)["inspiration"], emit)
            workspace.update_vibe(app_id, inspiration=info)
            if info["apk"]:
                _study(app_id, info, run, status, emit)
        provider, online, answer = _check(app_id, ai_check, run, status, emit)
        key_names = settings.write_env(app, provider)  # the one key the user agreed to, as EXPO_PUBLIC_* in .env
        plan = codex.parse_plan(answer) if commit == "create" else None
        if plan:
            given = workspace.read_vibe(app_id)["name"]
            plan["name"] = given if given != "New app" else plan["name"]
            if plan["name"]:  # shown on the card while the user reviews
                _set_name(app_id, plan["name"])
            emit("build", "features: " + "; ".join(plan["features"]))
        while True:
            if plan and app_id in workspace.HOLDS:
                plan = _review(app_id, plan, status)
            if plan:
                if plan["name"]:  # again: the review may change it, and a rollback resets app.json
                    _set_name(app_id, plan["name"])
                workspace.update_vibe(app_id, features=plan["features"], ideas=plan["extras"])
            status("coding", **({"plan": plan} if plan else {}))
            if codex.references(app):
                emit("build", "prompt:" + codex.references_block(app).rstrip())
            try:
                message = run(app, prompt(info, plan) + settings.keys_block(key_names) + codex.online_block(online),
                              emit, mcp=bool(info and info["apk"] and not study),
                              images=codex.references(app))
                break
            except Exception:
                if not plan or app_id not in workspace.HOLDS or app_id in workspace.CANCELLED:
                    raise
                emit("build", "stopped writing the code so you can review the features")
                vibe = workspace.read_vibe(app_id)  # uncommitted job state (ai, online, inspiration, model)
                workspace.rollback(app, before)
                workspace.update_vibe(app_id, **vibe)
        workspace.HOLDS.discard(app_id)
        if commit == "create":
            changes = subprocess.run(["git", "status", "--porcelain", "--", "app", "src", "modules"],
                                     cwd=app, capture_output=True, text=True, check=True)
            if not changes.stdout.strip():
                raise RuntimeError("The assistant made no app changes. Check the technical log and try again.")
        after(message)
        icons.ensure(app, emit)
        workspace.commit(app, f"{agent}: {commit}")

        error = None
        for round_ in range(MAX_FIX_ROUNDS + 1):
            status("building", round=round_)
            error = build(app, emit)
            if error is None:
                break
            if round_ == MAX_FIX_ROUNDS:
                break
            status("fixing", round=round_ + 1)
            run(app, codex.FIX.format(error=error) + (codex.GAME if game else ""), emit)
            workspace.commit(app, f"{agent}: fix {round_ + 1}")

        if error:
            status("failed", error=error[-4000:], fix_rounds=MAX_FIX_ROUNDS)
        else:
            summary = message.split("\n", 1)[-1] if message.startswith("NAME:") else message
            export_preview(app, emit)
            status("ready", fix_rounds=round_, summary=summary.strip()[:1000])
    except Exception as e:  # noqa: BLE001
        if app_id not in workspace.CANCELLED:
            workspace.write_status(app_id, "failed", error=str(e)[-4000:])
            emit("status", "failed")
        else:
            if commit != "create":  # a cancelled revise puts the app back to how it was before
                try:
                    workspace.rollback(app, before)
                except subprocess.CalledProcessError as git_error:
                    emit("build", f"could not restore the previous version: {git_error}")
            workspace.write_status(app_id, "cancelled")
            emit("status", "cancelled")
    finally:
        workspace.end_job(app_id)


def _bump_version(app_id: str) -> None:
    app_json = workspace.app_dir(app_id) / "app.json"
    data = json.loads(app_json.read_text("utf-8-sig"))
    parts = str(data["expo"].get("version", "1.0.0")).split(".")
    while len(parts) < 3:
        parts.append("0")
    parts[-1] = str(int(parts[-1] or 0) + 1)
    data["expo"]["version"] = ".".join(parts)
    app_json.write_text(json.dumps(data, indent=2) + "\n", "utf-8")


def _apply_name(app_id: str, message: str) -> None:
    m = re.match(r"\s*NAME:\s*(.+)", message)
    if m:
        _set_name(app_id, m.group(1).strip().strip("*`\"")[:40])


def _set_name(app_id: str, name: str) -> None:
    workspace.update_vibe(app_id, name=name)
    app_json = workspace.app_dir(app_id) / "app.json"
    data = json.loads(app_json.read_text("utf-8"))
    data["expo"]["name"] = name
    app_json.write_text(json.dumps(data, indent=2) + "\n", "utf-8")


def permissions(app_id: str) -> list[str]:
    if workspace.read_vibe(app_id).get("platform", "android") == "ios":
        app_json = json.loads((workspace.app_dir(app_id) / "app.json").read_text("utf-8-sig"))
        info = app_json["expo"].get("ios", {}).get("infoPlist", {})
        for native_info in (workspace.app_dir(app_id) / "ios").glob("*/Info.plist"):
            info.update(plistlib.loads(native_info.read_bytes()))
        return sorted(k for k in info if k.endswith("UsageDescription"))
    manifest = workspace.app_dir(app_id) / "android" / "app" / "src" / "main" / "AndroidManifest.xml"
    if not manifest.exists():
        return []
    return sorted(set(re.findall(r'<uses-permission[^>]*android:name="([^"]+)"', manifest.read_text("utf-8"))))
