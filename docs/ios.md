# iPhone and iPad (macOS)

Optional: skip this page if you only build Android apps. Windows and Linux never need any of it.
The dashboard and coding agent run on your Mac, just like the Android workflow. iOS builds use
local Xcode release builds and Apple development signing; no cloud build service is needed.

You don't need to remember the steps. `setup.sh` ends with this checklist on a Mac, and the dashboard
shows the same list under **Settings → iPhone and iPad** with a **Check again** button. Each step
shows `ok` or the exact next step. Do them in this order:

| # | Checkpoint | What to do |
|---|---|---|
| 1 | Xcode installed and set up | Install Xcode from the App Store, open it once to finish setup, then select it in Xcode → Settings → Locations → Command Line Tools. |
| 2 | CocoaPods installed | `brew install cocoapods` (or `sudo gem install cocoapods`), then restart sayn. |
| 3 | Apple account added to Xcode | Xcode → Settings → Accounts → + → sign in with your Apple ID. A free account works. |
| 4 | Signing team chosen in sayn | In sayn's Settings, pick the team Xcode found (or type its 10-character ID, or set `VIBE_IOS_TEAM`). |
| 5 | iPhone or iPad connected | Plug it in with a cable and unlock it. |
| 6 | It trusts this Mac | Tap **Trust** on the phone and enter its passcode. |
| 7 | Developer Mode on | On the phone: Settings → Privacy & Security → Developer Mode, then restart. If it's missing, open Xcode → Window → Devices and Simulators with the phone plugged in, then look again. |

Steps 1 and 2 are enough for the iOS Simulator. After that, choose **iPhone / iPad** in New app or Make my own version, select the device, then generate and install the app.
Certificates and provisioning profiles are created automatically during the first device build.

If iOS blocks the first launch, trust your developer profile in Settings → General → VPN & Device Management, then install again.

A free Personal Team can sign local test installs, which expire after seven days and need rebuilding.
Apple also limits free provisioning; see [Apple's account overview](https://developer.apple.com/help/account/basics/about-your-developer-account).
For a Simulator build, start a Simulator in Xcode, choose **iOS Simulator**, and select it. It requires no signing team.
Device and Simulator builds are different targets: install each on the matching device type.

The current CLI can capture Android and Simulator screenshots. For a physical iPhone/iPad, use
Xcode to capture its screen; successful installation does not depend on a screenshot. Native hardware
features such as Bluetooth need testing on a real device. Browser previews remain available for compatible screens.
