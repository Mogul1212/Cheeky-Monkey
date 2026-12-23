# Mission Control Labels

A small menu bar app for macOS 13 or later. When Mission Control opens (three-finger swipe up, F3 or
any other way), it puts the program's icon and name on every window.

## Install

1. Install Apple's command line tools, if you don't have them: `xcode-select --install`
2. In this folder, run `bash build.sh`
3. Run `cp -R "build/Mission Control Labels.app" /Applications/`
4. Run `open "/Applications/Mission Control Labels.app"`
5. When asked, turn the app on in System Settings > Privacy & Security > Accessibility.

To start it automatically, choose **Open at Login** from its menu bar icon.

## Good to know

- Only windows that Mission Control shows get a badge. Hidden or minimized programs, and programs with
  no window, don't appear there. A program with three windows gets three badges.
- After rebuilding, macOS treats it as a new app. If the badges stop, remove it from the Accessibility
  list with the minus button, then open it again and allow it.
- Apple has no official way to read Mission Control, so a macOS update can break this. The app handles
  both known layouts: the Dock (up to macOS 26) and WindowManager (macOS 27).
- On macOS 26 and earlier, windows are matched to programs by title and shape. A window that can't be
  matched with confidence gets no badge.
- The app doesn't use the network or record the screen.

## Files

- `Sources/MissionControl.swift`: detects Mission Control and finds its windows
- `Sources/Matching.swift`: works out which program a window belongs to (tested by `Tests/main.swift`)
- `Sources/Overlay.swift`: the look of the badges. Change sizes and colours in `drawBadge`.
- `Sources/main.swift`: the menu bar icon and startup
