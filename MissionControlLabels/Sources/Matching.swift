import Foundation

// Works out which program a Mission Control thumbnail belongs to.
// Foundation only, so Tests/main.swift can check it without Mission Control.

/// macOS 27 names thumbnails "<bundle id>.space.<space id>". Earlier versions don't.
func parseThumbnailIdentifier(_ identifier: String) -> (bundleID: String, spaceID: Int)? {
    guard let marker = identifier.range(of: ".space.", options: .backwards),
          marker.lowerBound > identifier.startIndex,
          let space = Int(identifier[marker.upperBound...]) else { return nil }
    return (String(identifier[..<marker.lowerBound]), space)
}

struct WindowCandidate {
    var pid: Int32
    var appName: String
    var title: String  // empty when unknown
    var size: CGSize
}

/// 0 is the best match, nil is no match.
private func titleRank(label: String, candidate: WindowCandidate) -> Int? {
    let title = candidate.title
    if !title.isEmpty {
        if title == label { return 0 }
        // Mission Control shortens long titles with an ellipsis, often in the middle.
        let parts = label.components(separatedBy: "…")
        if parts.count == 2, parts[0].count + parts[1].count >= 3,
           title.count >= parts[0].count + parts[1].count,
           title.hasPrefix(parts[0]), title.hasSuffix(parts[1]) || parts[1].isEmpty { return 1 }
        if title.hasPrefix(label) || label.hasPrefix(title) { return 2 }
    }
    return candidate.appName == label ? 3 : nil
}

private func shapeDifference(_ a: CGSize, _ b: CGSize) -> Double {
    guard a.width > 0, a.height > 0, b.width > 0, b.height > 0 else { return .infinity }
    return abs(log(Double(a.width / a.height) / Double(b.width / b.height)))
}

/// Matches by title, then by shape. Returns nil rather than guess between programs.
func matchProgram(label: String, size: CGSize, candidates: [WindowCandidate]) -> Int32? {
    if !label.isEmpty {
        let ranked = candidates.compactMap { c in titleRank(label: label, candidate: c).map { ($0, c) } }
        if let best = ranked.map({ $0.0 }).min() {
            return ranked.filter { $0.0 == best }
                .min { shapeDifference($0.1.size, size) < shapeDifference($1.1.size, size) }?.1.pid
        }
    }
    let sameShape = Set(candidates.filter { shapeDifference($0.size, size) < 0.02 }.map { $0.pid })
    return sameShape.count == 1 ? sameShape.first : nil
}
