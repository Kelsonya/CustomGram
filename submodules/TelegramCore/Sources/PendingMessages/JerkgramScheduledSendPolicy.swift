import Foundation

/// The legacy "Scheduled Send" preference (`jerkgram.GhostMode.ScheduledSend`, default off): every send of the
/// chat composer goes out as a message scheduled `delaySeconds` ahead. It is an intentional delay, and only that:
/// one decision for every call site, Foundation only (host-tested in `JerkgramScheduledSendPolicyTests`).
///
/// - An explicit schedule (the Schedule button, a scheduled-messages list send, a reminder to Saved Messages) is
///   always the caller's time, whatever the preference says.
/// - Where a scheduled message is refused (secret chats, bots) or is a notebook rather than a hidden send (Saved
///   Messages: a scheduled one there is a reminder), and where a delay changes the message (self-destructing
///   media, a batch that is already scheduled), the preference does not apply and the message goes out at once.
///
/// The Wraithgram send delay (`WGSendDelayPolicy`) has the same exemptions; it skips whatever this adds.
public enum JerkgramScheduledSendPolicy {
    public static let preferenceKey = "jerkgram.GhostMode.ScheduledSend"
    /// The server sends at once anything scheduled less than ~10 s ahead; 12 keeps a margin.
    public static let delaySeconds: Int32 = 12

    public enum Target: Equatable {
        case ordinary
        case savedMessages
        case secretChat
        case bot

        public init(isAccountPeer: Bool, isSecretChat: Bool, isBot: Bool) {
            if isAccountPeer {
                self = .savedMessages
            } else if isSecretChat {
                self = .secretChat
            } else if isBot {
                self = .bot
            } else {
                self = .ordinary
            }
        }
    }

    /// The schedule time for one send: nil = send now.
    public static func scheduleTime(
        enabled: Bool,
        explicitScheduleTime: Int32?,
        hasExistingSchedule: Bool,
        isSelfDestructing: Bool,
        inScheduledMessages: Bool,
        target: Target,
        now: Int32
    ) -> Int32? {
        if let explicitScheduleTime {
            return explicitScheduleTime
        }
        if !enabled || hasExistingSchedule || isSelfDestructing || inScheduledMessages {
            return nil
        }
        if target != .ordinary {
            return nil
        }
        return now + JerkgramScheduledSendPolicy.delaySeconds
    }

    /// Whether the preference would delay a send to `target` with no explicit schedule (the composer uses it to
    /// decide between the delayed-send hand-over and the ordinary send animation).
    public static func delaysSend(enabled: Bool, explicitScheduleTime: Int32?, inScheduledMessages: Bool, target: Target) -> Bool {
        return JerkgramScheduledSendPolicy.scheduleTime(enabled: enabled, explicitScheduleTime: explicitScheduleTime, hasExistingSchedule: false, isSelfDestructing: false, inScheduledMessages: inScheduledMessages, target: target, now: 0) != nil
    }
}
