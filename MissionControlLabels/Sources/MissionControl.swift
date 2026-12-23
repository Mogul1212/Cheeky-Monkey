import AppKit
import ApplicationServices

struct Thumbnail {
    var identifier: String
    var label: String
    var frame: CGRect  // top-left origin, as Accessibility reports it
}

struct Badge: Equatable {
    var pid: pid_t
    var frame: CGRect
}

// MARK: - Accessibility helpers

private func attribute(_ element: AXUIElement, _ name: String) -> CFTypeRef? {
    var value: CFTypeRef?
    return AXUIElementCopyAttributeValue(element, name as CFString, &value) == .success ? value : nil
}

private func string(_ element: AXUIElement, _ name: String) -> String {
    attribute(element, name) as? String ?? ""
}

private func elements(_ element: AXUIElement, _ name: String) -> [AXUIElement] {
    attribute(element, name) as? [AXUIElement] ?? []
}

private func size(of element: AXUIElement) -> CGSize? {
    guard let value = attribute(element, kAXSizeAttribute), CFGetTypeID(value) == AXValueGetTypeID() else { return nil }
    var size = CGSize.zero
    return AXValueGetValue(value as! AXValue, .cgSize, &size) ? size : nil
}

private func frame(of element: AXUIElement) -> CGRect? {
    guard let size = size(of: element),
          let value = attribute(element, kAXPositionAttribute), CFGetTypeID(value) == AXValueGetTypeID() else { return nil }
    var origin = CGPoint.zero
    return AXValueGetValue(value as! AXValue, .cgPoint, &origin) ? CGRect(origin: origin, size: size) : nil
}

// MARK: - Which desktops are showing

/// macOS 27 also lists windows on other desktops, and only a private call says which desktops
/// are showing. It is looked up at run time: if Apple removes it, nothing gets filtered out.
private enum Desktops {
    private typealias Connection = @convention(c) () -> Int32
    private typealias CopySpaces = @convention(c) (Int32) -> Unmanaged<CFArray>?

    private static func symbol(_ name: String) -> UnsafeMutableRawPointer? {
        dlsym(UnsafeMutableRawPointer(bitPattern: -2), name)  // -2 is RTLD_DEFAULT
    }
    private static let connection = symbol("CGSMainConnectionID").map { unsafeBitCast($0, to: Connection.self) }
    private static let copySpaces = symbol("CGSCopyManagedDisplaySpaces").map { unsafeBitCast($0, to: CopySpaces.self) }

    static func showing() -> Set<Int> {
        guard let connection, let copySpaces,
              let displays = copySpaces(connection())?.takeRetainedValue() as? [[String: Any]] else { return [] }
        return Set(displays.compactMap { ($0["Current Space"] as? [String: Any])?["id64"] as? Int })
    }
}

// MARK: - Watcher

/// Checks regularly whether Mission Control is open and reports a badge for each window in it.
/// Polling is deliberate: the open/close notifications changed between macOS versions.
final class MissionControlWatcher {
    /// Called on the main thread. An empty list means there is nothing to show.
    var onChange: @MainActor ([Badge]) -> Void = { _ in }

    private let queue = DispatchQueue(label: "mission-control-watcher", qos: .userInteractive)
    private var previousFrames: [CGRect] = []
    private var shown: [Badge] = []
    private var candidates: [WindowCandidate] = []
    private var candidatesDate = Date.distantPast

    func start() { queue.async { self.tick() } }

    private func tick() {
        var delay = 1.0  // still waiting for the Accessibility permission
        if AXIsProcessTrusted() {
            let thumbnails = findThumbnails()
            // Leave out anything still moving, so badges don't trail behind the animation.
            let settled = thumbnails.filter { t in previousFrames.contains { isSame($0, t.frame) } }
            previousFrames = thumbnails.map { $0.frame }
            publish(badges(for: settled))
            if thumbnails.isEmpty { candidatesDate = .distantPast }
            delay = thumbnails.isEmpty ? 0.15 : 0.05
        } else {
            publish([])
        }
        queue.asyncAfter(deadline: .now() + delay) { [weak self] in self?.tick() }
    }

    private func isSame(_ a: CGRect, _ b: CGRect) -> Bool {
        abs(a.minX - b.minX) < 1 && abs(a.minY - b.minY) < 1
            && abs(a.width - b.width) < 1 && abs(a.height - b.height) < 1
    }

    private func publish(_ badges: [Badge]) {
        guard badges != shown else { return }
        shown = badges
        DispatchQueue.main.async { self.onChange(badges) }
    }

    /// The Dock runs Mission Control up to macOS 26, WindowManager from macOS 27.
    private func findThumbnails() -> [Thumbnail] {
        for bundleID in ["com.apple.WindowManager", "com.apple.dock"] {
            guard let host = NSRunningApplication.runningApplications(withBundleIdentifier: bundleID).first else { continue }
            let app = AXUIElementCreateApplication(host.processIdentifier)
            AXUIElementSetMessagingTimeout(app, 0.5)
            var found: [Thumbnail] = []
            for child in elements(app, kAXChildrenAttribute)
            where ["mc", "mc.display"].contains(string(child, kAXIdentifierAttribute)) {
                collectThumbnails(in: child, depth: 0, into: &found)
            }
            if !found.isEmpty { return onShowingDesktops(found) }
        }
        return []
    }

    private func collectThumbnails(in element: AXUIElement, depth: Int, into found: inout [Thumbnail]) {
        guard depth < 5 else { return }
        for child in elements(element, kAXChildrenAttribute) {
            let identifier = string(child, kAXIdentifierAttribute)
            if identifier.hasPrefix("mc.spaces") { continue }  // the row of desktops along the top
            if string(child, kAXRoleAttribute) == kAXButtonRole {
                guard let frame = frame(of: child), frame.width > 40, frame.height > 40 else { continue }
                var label = string(child, kAXTitleAttribute)
                if label.isEmpty { label = string(child, kAXDescriptionAttribute) }
                found.append(Thumbnail(identifier: identifier, label: label, frame: frame))
            } else {
                collectThumbnails(in: child, depth: depth + 1, into: &found)
            }
        }
    }

    private func onShowingDesktops(_ thumbnails: [Thumbnail]) -> [Thumbnail] {
        guard thumbnails.contains(where: { parseThumbnailIdentifier($0.identifier) != nil }) else { return thumbnails }
        let showing = Desktops.showing()
        guard !showing.isEmpty else { return thumbnails }
        return thumbnails.filter { t in
            parseThumbnailIdentifier(t.identifier).map { showing.contains($0.spaceID) } ?? true
        }
    }

    private func badges(for thumbnails: [Thumbnail]) -> [Badge] {
        thumbnails.compactMap { t in
            program(for: t).map { Badge(pid: $0, frame: t.frame) }
        }
    }

    private func program(for thumbnail: Thumbnail) -> pid_t? {
        if let bundleID = parseThumbnailIdentifier(thumbnail.identifier)?.bundleID,
           let app = NSRunningApplication.runningApplications(withBundleIdentifier: bundleID).first {
            return app.processIdentifier
        }
        func match() -> pid_t? {
            matchProgram(label: thumbnail.label, size: thumbnail.frame.size, candidates: candidates)
        }
        if let pid = match() { return pid }
        guard Date().timeIntervalSince(candidatesDate) > 1 else { return nil }
        candidates = openWindows()
        candidatesDate = Date()
        return match()
    }

    /// Every ordinary window on screen. Titles come from Accessibility, because reading them
    /// from the window list would need the Screen Recording permission too.
    private func openWindows() -> [WindowCandidate] {
        let options: CGWindowListOption = [.optionOnScreenOnly, .excludeDesktopElements]
        let list = CGWindowListCopyWindowInfo(options, kCGNullWindowID) as? [[String: Any]] ?? []
        var result: [WindowCandidate] = []
        var names: [pid_t: String] = [:]
        for info in list {
            guard info[kCGWindowLayer as String] as? Int == 0,
                  let pid = info[kCGWindowOwnerPID as String] as? pid_t, pid != getpid(),
                  let bounds = info[kCGWindowBounds as String] as? NSDictionary,
                  let rect = CGRect(dictionaryRepresentation: bounds as CFDictionary), rect.width > 40, rect.height > 40 else { continue }
            let name = names[pid] ?? NSRunningApplication(processIdentifier: pid)?.localizedName ?? ""
            names[pid] = name
            result.append(WindowCandidate(pid: pid, appName: name, title: "", size: rect.size))
        }
        for (pid, name) in names {
            let app = AXUIElementCreateApplication(pid)
            AXUIElementSetMessagingTimeout(app, 0.2)  // don't let a frozen program hold up the rest
            for window in elements(app, kAXWindowsAttribute) {
                let title = string(window, kAXTitleAttribute)
                guard !title.isEmpty, let size = size(of: window) else { continue }
                result.append(WindowCandidate(pid: pid, appName: name, title: title, size: size))
            }
        }
        return result
    }
}
