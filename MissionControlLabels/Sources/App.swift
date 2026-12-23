import AppKit
import ApplicationServices
import ServiceManagement

@MainActor
final class AppDelegate: NSObject, NSApplicationDelegate, NSMenuDelegate {
    private let statusItem = NSStatusBar.system.statusItem(withLength: NSStatusItem.squareLength)
    private let permissionItem = NSMenuItem(title: "Allow Accessibility Access…", action: #selector(AppDelegate.openPermission), keyEquivalent: "")
    private let loginItem = NSMenuItem(title: "Open at Login", action: #selector(AppDelegate.toggleLogin), keyEquivalent: "")
    private let watcher = MissionControlWatcher()
    private let overlay = Overlay()

    func applicationDidFinishLaunching(_ notification: Notification) {
        statusItem.button?.image = NSImage(systemSymbolName: "rectangle.3.group", accessibilityDescription: "Mission Control Labels")
        let menu = NSMenu()
        menu.delegate = self
        permissionItem.target = self
        loginItem.target = self
        menu.addItem(permissionItem)
        menu.addItem(loginItem)
        menu.addItem(.separator())
        menu.addItem(NSMenuItem(title: "Quit Mission Control Labels", action: #selector(NSApplication.terminate(_:)), keyEquivalent: "q"))
        statusItem.menu = menu

        let options = [kAXTrustedCheckOptionPrompt.takeUnretainedValue() as String: true] as CFDictionary
        _ = AXIsProcessTrustedWithOptions(options)

        watcher.onChange = { [overlay] in overlay.show($0) }
        watcher.start()
    }

    func menuWillOpen(_ menu: NSMenu) {
        permissionItem.isHidden = AXIsProcessTrusted()
        loginItem.state = SMAppService.mainApp.status == .enabled ? .on : .off
    }

    @objc private func openPermission() {
        NSWorkspace.shared.open(URL(string: "x-apple.systempreferences:com.apple.preference.security?Privacy_Accessibility")!)
    }

    @objc private func toggleLogin() {
        do {
            if SMAppService.mainApp.status == .enabled {
                try SMAppService.mainApp.unregister()
            } else {
                try SMAppService.mainApp.register()
            }
        } catch {
            NSAlert(error: error).runModal()
        }
    }
}

@main
@MainActor
enum Launcher {
    private static let delegate = AppDelegate()  // NSApplication doesn't keep its delegate alive

    static func main() {
        let app = NSApplication.shared
        app.delegate = delegate
        app.setActivationPolicy(.accessory)  // menu bar only, no Dock icon
        app.run()
    }
}
