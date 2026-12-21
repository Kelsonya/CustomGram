import Foundation
import XCTest

// Host tests of the anti-delete capture decision, compiled together with
// Sources/AntiDelete/Capture/WGAntiDeletePolicy.swift (target WGFeaturesSharedTests).
// Run: ./build-input/bazel-9.2.0-darwin-arm64 test //Wraithgram/Features/Shared:WGFeaturesSharedTests

final class WGAntiDeleteDecisionTests: XCTestCase {
    private func decide(
        isIncoming: Bool,
        isSecretChat: Bool = false,
        isExcluded: Bool = false,
        source: WGAntiDeletePolicySource,
        enabled: Bool = true,
        keepOwn: Bool = true,
        keepSelfDestructing: Bool = true,
        secretChats: Bool = true
    ) -> Bool {
        return WGAntiDeleteDecision.keepsDeleted(
            isIncoming: isIncoming,
            isSecretChat: isSecretChat,
            isExcluded: isExcluded,
            source: source,
            enabled: enabled,
            keepOwn: keepOwn,
            keepSelfDestructing: keepSelfDestructing,
            secretChats: secretChats
        )
    }

    // remoteUpdate / historyValidation / secretChat: an incoming message follows «enabled», an
    // outgoing one follows «keepOwn» — somebody else deleted it, so one's own copy deleted from
    // another device still counts as own.
    func testRemoteSourcesFollowEnabledForIncomingAndKeepOwnForOutgoing() {
        for source: WGAntiDeletePolicySource in [.remoteUpdate, .historyValidation, .secretChat] {
            XCTAssertTrue(self.decide(isIncoming: true, source: source, enabled: true, keepOwn: false))
            XCTAssertFalse(self.decide(isIncoming: true, source: source, enabled: false, keepOwn: true))
            XCTAssertTrue(self.decide(isIncoming: false, source: source, enabled: false, keepOwn: true))
            XCTAssertFalse(self.decide(isIncoming: false, source: source, enabled: true, keepOwn: false))
        }
    }

    // autoremoveTimer: only incoming self-destructing messages are kept; one's own always expire.
    func testAutoremoveTimerOnlyKeepsIncoming() {
        XCTAssertTrue(self.decide(isIncoming: true, source: .autoremoveTimer, keepSelfDestructing: true))
        XCTAssertFalse(self.decide(isIncoming: true, source: .autoremoveTimer, keepSelfDestructing: false))
        XCTAssertFalse(self.decide(isIncoming: false, source: .autoremoveTimer, keepSelfDestructing: true))
    }

    // localForEveryone («Delete for everyone» locally): only one's own outgoing messages stay.
    func testLocalForEveryoneOnlyKeepsOutgoing() {
        XCTAssertTrue(self.decide(isIncoming: false, source: .localForEveryone, keepOwn: true))
        XCTAssertFalse(self.decide(isIncoming: false, source: .localForEveryone, keepOwn: false))
        XCTAssertFalse(self.decide(isIncoming: true, source: .localForEveryone, keepOwn: true))
    }

    // A secret chat without «Секретные чаты» drops everything except its own autoremove timer,
    // which is the self-destructing message itself (build 196 regression).
    func testSecretChatWithoutSwitchKeepsOnlyItsOwnTimer() {
        XCTAssertFalse(self.decide(isIncoming: true, isSecretChat: true, source: .remoteUpdate, enabled: true, secretChats: false))
        XCTAssertFalse(self.decide(isIncoming: false, isSecretChat: true, source: .localForEveryone, keepOwn: true, secretChats: false))
        XCTAssertTrue(self.decide(isIncoming: true, isSecretChat: true, source: .autoremoveTimer, keepSelfDestructing: true, secretChats: false))
    }

    // The same secret chat with the switch on behaves like any other chat.
    func testSecretChatWithSwitchBehavesLikeAnyOtherChat() {
        XCTAssertTrue(self.decide(isIncoming: true, isSecretChat: true, source: .remoteUpdate, enabled: true, secretChats: true))
    }

    // An excluded chat (by peer, folder or kind) never keeps a deletion, regardless of source.
    func testExclusionWinsOverEverySource() {
        for source: WGAntiDeletePolicySource in [.remoteUpdate, .historyValidation, .secretChat, .autoremoveTimer, .localForEveryone] {
            XCTAssertFalse(self.decide(isIncoming: true, isExcluded: true, source: source, enabled: true, keepOwn: true, keepSelfDestructing: true))
            XCTAssertFalse(self.decide(isIncoming: false, isExcluded: true, source: source, enabled: true, keepOwn: true, keepSelfDestructing: true))
        }
    }
}
