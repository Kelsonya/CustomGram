import Foundation

/// Where a deletion comes from, as `WGAntiDeletePolicy` needs it. Mirrors `WGDeletionSource`
/// (`WGHooks`) case for case; `WGAntiDeleteCapture.policySource(_:)` converts one into the other
/// at the only call site. Kept separate (instead of reusing `WGDeletionSource` itself) so this
/// file — and its decisions — stay testable without pulling in WGHooks' UI dependencies
/// (Display, AsyncDisplayKit, AccountContext…) just for one enum.
public enum WGAntiDeletePolicySource: Equatable {
    case remoteUpdate
    case historyValidation
    case secretChat
    case autoremoveTimer
    case localForEveryone
}

/// The pure decision behind `WGAntiDeletePolicy.keepsDeleted`: Foundation-only, so it is
/// host-tested directly without constructing a `Message`/`Peer`. `keepsDeleted` extracts these
/// primitives from the real message/chat and the current settings, then delegates here.
public enum WGAntiDeleteDecision {
    public static func keepsDeleted(
        isIncoming: Bool,
        isSecretChat: Bool,
        isExcluded: Bool,
        source: WGAntiDeletePolicySource,
        enabled: Bool,
        keepOwn: Bool,
        keepSelfDestructing: Bool,
        secretChats: Bool
    ) -> Bool {
        // A secret chat's timer is the self-destructing message itself: «Сохранять исчезающие» keeps it
        // without «Секретные чаты», as the old client did (report on build 196: the timers of secret
        // chats were not kept, and the migration never sets the switch). The switch is about what the
        // other side deletes, clears or edits there.
        if isSecretChat && !secretChats && source != .autoremoveTimer {
            return false
        }
        if isExcluded {
            return false
        }
        switch source {
        case .remoteUpdate, .historyValidation, .secretChat:
            // Somebody else deleted it; one's own messages deleted from another device count as own.
            return isIncoming ? enabled : keepOwn
        case .autoremoveTimer:
            // Only what others sent: one's own self-destructing messages disappear as usual.
            return isIncoming && keepSelfDestructing
        case .localForEveryone:
            // «Delete for everyone» here: only one's own messages stay.
            return !isIncoming && keepOwn
        }
    }
}
