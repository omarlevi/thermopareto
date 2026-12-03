# RPOL·BPT7 — Xcode project

Open **`RPOLBPT7.xcodeproj`** in Xcode.

## Run it on your iPhone

1. Plug the phone in and unlock it.
2. In Xcode's sidebar click the blue **RPOLBPT7** project icon → **TARGETS → RPOLBPT7** → **Signing & Capabilities**.
3. Tick **Automatically manage signing**, then pick your **Team**. A free Apple ID works — add it under
   Xcode → Settings → Accounts if it isn't listed.
4. If signing complains the bundle ID is taken, change **Bundle Identifier** to something unique, e.g.
   `com.yourname.rpolbpt7`.
5. Pick your iPhone from the device menu at the top, then press **⌘R**.
6. First run only: on the phone go to **Settings → General → VPN & Device Management**, and trust your
   developer certificate. Then launch the app again.

With a free Apple ID the app stays installed for 7 days before it needs rebuilding. A paid developer
account ($99/yr) removes that limit. Neither is needed for the simulator.

## Run it in the simulator instead

Pick any iPhone simulator from the device menu and press ⌘R. No signing, no account.

## Layout

```
RPOLBPT7/
  App.swift      all four screens: Molecule, Results, Figures, Hits
  Data.swift     generated — regenerate with ../build_app.py, do not hand-edit
  Assets.xcassets/AppIcon.appiconset   the icon
```

`Data.swift` is produced from the result files by `../build_app.py`. If the analysis is rerun, run that
script again rather than editing the Swift by hand.
