import Foundation

var failures = 0
func check(_ ok: Bool, _ name: String) {
    print(ok ? "ok    \(name)" : "FAIL  \(name)")
    if !ok { failures += 1 }
}

let parsed = parseThumbnailIdentifier("com.apple.systempreferences.space.12")
check(parsed?.bundleID == "com.apple.systempreferences" && parsed?.spaceID == 12, "macOS 27 identifier")
check(parseThumbnailIdentifier("com.space.app.space.3")?.bundleID == "com.space.app", "bundle id containing .space.")
check(parseThumbnailIdentifier("mc.windows") == nil, "other identifier")
check(parseThumbnailIdentifier(".space.1") == nil, "missing bundle id")

let wide = CGSize(width: 1600, height: 900), tall = CGSize(width: 600, height: 900)
let windows = [
    WindowCandidate(pid: 1, appName: "Safari", title: "Apple", size: wide),
    WindowCandidate(pid: 2, appName: "Notes", title: "Shopping list for the long weekend", size: tall),
    WindowCandidate(pid: 3, appName: "TextEdit", title: "Untitled", size: wide),
    WindowCandidate(pid: 4, appName: "Preview", title: "Untitled", size: tall),
    WindowCandidate(pid: 5, appName: "Calculator", title: "", size: CGSize(width: 300, height: 320)),
]
func match(_ label: String, _ size: CGSize) -> Int32? { matchProgram(label: label, size: size, candidates: windows) }
check(match("Apple", CGSize(width: 320, height: 180)) == 1, "exact title")
check(match("Shopping…weekend", CGSize(width: 60, height: 90)) == 2, "shortened title")
check(match("Untitled", CGSize(width: 320, height: 180)) == 3, "same title, wide window")
check(match("Untitled", CGSize(width: 120, height: 180)) == 4, "same title, tall window")
check(match("Calculator", CGSize(width: 150, height: 160)) == 5, "program name as label")
check(match("", CGSize(width: 150, height: 160)) == 5, "no label, unique shape")
check(match("Unknown", CGSize(width: 320, height: 180)) == nil, "ambiguous shape gives no badge")
check(match("…", CGSize(width: 10, height: 900)) == nil, "bare ellipsis matches nothing")

exit(failures == 0 ? 0 : 1)
