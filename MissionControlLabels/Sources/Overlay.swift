import AppKit

/// Draws the badges in one see-through, click-through panel per screen.
@MainActor
final class Overlay {
    private var panels: [NSPanel] = []

    func show(_ badges: [Badge]) {
        guard !badges.isEmpty, let primary = NSScreen.screens.first else {
            panels.forEach { $0.orderOut(nil) }
            return
        }
        let screens = NSScreen.screens
        while panels.count < screens.count { panels.append(makePanel()) }
        while panels.count > screens.count { panels.removeLast().orderOut(nil) }

        for (panel, screen) in zip(panels, screens) {
            // Accessibility measures down from the top of the primary screen, AppKit up from its bottom.
            let area = CGRect(x: screen.frame.minX, y: primary.frame.maxY - screen.frame.maxY,
                              width: screen.frame.width, height: screen.frame.height)
            panel.setFrame(screen.frame, display: false)
            (panel.contentView as? BadgeView)?.badges = badges
                .filter { area.contains(CGPoint(x: $0.frame.midX, y: $0.frame.midY)) }
                .map { Badge(pid: $0.pid, frame: $0.frame.offsetBy(dx: -area.minX, dy: -area.minY)) }
            panel.orderFrontRegardless()
        }
    }

    private func makePanel() -> NSPanel {
        let panel = NSPanel(contentRect: .zero, styleMask: [.borderless, .nonactivatingPanel],
                            backing: .buffered, defer: false)
        panel.isReleasedWhenClosed = false
        panel.level = .screenSaver  // above Mission Control
        // "stationary" keeps Mission Control from treating the panel as one more window.
        panel.collectionBehavior = [.canJoinAllSpaces, .stationary, .ignoresCycle, .fullScreenAuxiliary]
        panel.isOpaque = false
        panel.backgroundColor = .clear
        panel.hasShadow = false
        panel.ignoresMouseEvents = true
        panel.hidesOnDeactivate = false
        panel.animationBehavior = .none
        panel.contentView = BadgeView()
        return panel
    }
}

final class BadgeView: NSView {
    var badges: [Badge] = [] { didSet { needsDisplay = true } }

    override var isFlipped: Bool { true }

    override func draw(_ dirtyRect: NSRect) {
        for badge in badges {
            guard let app = NSRunningApplication(processIdentifier: badge.pid) else { continue }
            drawBadge(icon: app.icon, name: app.localizedName ?? "", on: badge.frame)
        }
    }

    /// Icon with the name under it, centred near the bottom of the thumbnail.
    private func drawBadge(icon: NSImage?, name: String, on thumbnail: CGRect) {
        let iconSize = min(64, max(28, thumbnail.height * 0.4))
        let padding: CGFloat = 8
        let style = NSMutableParagraphStyle()
        style.alignment = .center
        style.lineBreakMode = .byTruncatingTail
        let text = NSAttributedString(string: name, attributes: [
            .font: NSFont.systemFont(ofSize: 13, weight: .semibold),
            .foregroundColor: NSColor.white,
            .paragraphStyle: style,
        ])
        let textSize = text.size()
        let textWidth = min(ceil(textSize.width), max(80, thumbnail.width - 4 * padding))
        let width = max(iconSize, textWidth) + 2 * padding
        let height = iconSize + 2 + ceil(textSize.height) + 2 * padding

        var box = CGRect(x: thumbnail.midX - width / 2, y: thumbnail.maxY - height - padding, width: width, height: height)
        box.origin.x = max(4, min(box.minX, bounds.width - width - 4))
        box.origin.y = max(4, min(box.minY, bounds.height - height - 4))

        NSColor.black.withAlphaComponent(0.65).setFill()
        NSBezierPath(roundedRect: box, xRadius: 12, yRadius: 12).fill()
        icon?.draw(in: CGRect(x: box.midX - iconSize / 2, y: box.minY + padding, width: iconSize, height: iconSize),
                   from: .zero, operation: .sourceOver, fraction: 1, respectFlipped: true, hints: nil)
        text.draw(with: CGRect(x: box.midX - textWidth / 2, y: box.minY + padding + iconSize + 2,
                               width: textWidth, height: ceil(textSize.height)),
                  options: [.usesLineFragmentOrigin, .truncatesLastVisibleLine], context: nil)
    }
}
