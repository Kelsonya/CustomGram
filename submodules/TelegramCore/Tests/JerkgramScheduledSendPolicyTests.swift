import XCTest
@testable import TelegramCore

/// The legacy "Scheduled Send" preference (`jerkgram.GhostMode.ScheduledSend`, default off) is an intentional
/// 12 s delay. It must never turn into a delay the user did not ask for: an explicit Schedule choice is kept as
/// is, and a chat that cannot take (or must not get) a scheduled message is sent at once.
final class JerkgramScheduledSendPolicyTests: XCTestCase {
    private let now: Int32 = 1_800_000_000

    private func time(
        enabled: Bool = true,
        explicit: Int32? = nil,
        hasExistingSchedule: Bool = false,
        isSelfDestructing: Bool = false,
        inScheduledMessages: Bool = false,
        target: JerkgramScheduledSendPolicy.Target = .ordinary
    ) -> Int32? {
        return JerkgramScheduledSendPolicy.scheduleTime(
            enabled: enabled,
            explicitScheduleTime: explicit,
            hasExistingSchedule: hasExistingSchedule,
            isSelfDestructing: isSelfDestructing,
            inScheduledMessages: inScheduledMessages,
            target: target,
            now: now
        )
    }

    func testEnabledPreferenceDelaysAnOrdinaryChatByTwelveSeconds() {
        XCTAssertEqual(self.time(), self.now + 12)
        XCTAssertEqual(JerkgramScheduledSendPolicy.delaySeconds, 12)
    }

    func testDisabledPreferenceNeverDelays() {
        XCTAssertNil(self.time(enabled: false))
        XCTAssertNil(self.time(enabled: false, target: .savedMessages))
    }

    func testExplicitScheduleIsKeptWhetherOrNotThePreferenceIsOn() {
        XCTAssertEqual(self.time(enabled: true, explicit: self.now + 3600), self.now + 3600)
        XCTAssertEqual(self.time(enabled: false, explicit: self.now + 3600), self.now + 3600)
    }

    func testExplicitScheduleIsKeptInChatsThatAreOtherwiseExempt() {
        // A reminder the user scheduled to Saved Messages is the point of the Schedule button.
        XCTAssertEqual(self.time(explicit: self.now + 600, target: .savedMessages), self.now + 600)
        XCTAssertEqual(self.time(explicit: self.now + 600, inScheduledMessages: true), self.now + 600)
    }

    func testSavedMessagesIsSentAtOnce() {
        XCTAssertNil(self.time(target: .savedMessages))
    }

    func testSecretChatsAndBotsAreSentAtOnce() {
        XCTAssertNil(self.time(target: .secretChat))
        XCTAssertNil(self.time(target: .bot))
    }

    func testBatchThatIsAlreadyScheduledIsNotRescheduled() {
        XCTAssertNil(self.time(hasExistingSchedule: true))
    }

    func testSelfDestructingMessageIsSentAtOnce() {
        XCTAssertNil(self.time(isSelfDestructing: true))
    }

    func testMessagesSentFromTheScheduledListAreNotDelayedAgain() {
        XCTAssertNil(self.time(inScheduledMessages: true))
    }

    func testTargetKindFollowsPeerIdentity() {
        XCTAssertEqual(JerkgramScheduledSendPolicy.Target(isAccountPeer: true, isSecretChat: false, isBot: false), .savedMessages)
        XCTAssertEqual(JerkgramScheduledSendPolicy.Target(isAccountPeer: false, isSecretChat: true, isBot: false), .secretChat)
        XCTAssertEqual(JerkgramScheduledSendPolicy.Target(isAccountPeer: false, isSecretChat: false, isBot: true), .bot)
        XCTAssertEqual(JerkgramScheduledSendPolicy.Target(isAccountPeer: false, isSecretChat: false, isBot: false), .ordinary)
        // Saved Messages wins over a bot flag (the account's own peer is never a bot).
        XCTAssertEqual(JerkgramScheduledSendPolicy.Target(isAccountPeer: true, isSecretChat: false, isBot: true), .savedMessages)
    }
}
