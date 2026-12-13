import Foundation
import WGCore

/// Entry point of the WGProfileExport feature module (W4-1): chat export.
public enum WGProfileExportModule {

    /// Declares settings, menu rows, hook handlers and migrations. Called once on the main
    /// thread from `WGFeatures.registerAll()`, before `WGHookRegistry.freeze()`.
    public static func register() {
        assert(Thread.isMainThread)
        WGChatExportSettings.declare()

        // The nick badges were removed: their switch and their cached table and pictures go once.
        WGMigrations.registerGlobal(id: "nickBadge.removed.v1") { _ in
            WGRetiredSettings.remove(keys: ["nickBadge.isEnabled"])
            if let cache = WGProfileExportPaths.cachesDirectory("nickBadge") {
                DispatchQueue.global(qos: .utility).async {
                    try? FileManager.default.removeItem(at: cache)
                }
            }
        }

        // Chat export: entry points; temporary trees of old jobs are removed off the main thread.
        WGChatExportMenu.register()
        WGChatExportManager.shared.removeStaleJobs()
    }
}
