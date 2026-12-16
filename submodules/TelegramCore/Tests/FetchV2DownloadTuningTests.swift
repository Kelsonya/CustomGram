import XCTest
@testable import TelegramCore

// The master-datacenter part size and parallelism of a FetchV2 download: the boost policy's values, then the features' tuning.
// The same functions serve the start of a download and a change of the boost mode while it runs.
final class FetchV2DownloadTuningTests: XCTestCase {
    private let kb: Int64 = 1024
    private let largeFile: Int64 = 50 * 1024 * 1024

    // Stands for a feature that raises the parts of large files (as `WGTransferTuning` does for "Download boost").
    private let raisePartSize: (Int64, Int64?) -> Int64 = { partSize, size in
        return (size ?? 0) > 1024 * 1024 ? max(partSize, 512 * 1024) : partSize
    }
    private let raisePendingParts: (Int, Int64?) -> Int = { pendingParts, size in
        return (size ?? 0) > 1024 * 1024 ? max(pendingParts, 8) : pendingParts
    }

    func testNoTuningKeepsThePoliciesValues() {
        let boost = JerkgramDownloadBoostPolicy.parameters(mode: .off, size: self.largeFile, isStory: false, fastDownloads: false, encrypted: false)

        XCTAssertEqual(boost.partSize, 128 * self.kb)
        XCTAssertEqual(boost.maxPendingParts, 6)
        XCTAssertEqual(fetchV2MasterPartSize(boostPartSize: boost.partSize, isStory: false, size: self.largeFile, tune: { part, _ in part }), 128 * self.kb)
        XCTAssertEqual(fetchV2MasterPendingParts(boostPendingParts: boost.maxPendingParts, size: self.largeFile, tune: { parts, _ in parts }), 6)
    }

    func testTuningRaisesALargeFilesPartsAndLeavesASmallFileAlone() {
        XCTAssertEqual(fetchV2MasterPartSize(boostPartSize: 128 * self.kb, isStory: false, size: self.largeFile, tune: self.raisePartSize), 512 * self.kb)
        XCTAssertEqual(fetchV2MasterPendingParts(boostPendingParts: 6, size: self.largeFile, tune: self.raisePendingParts), 8)
        XCTAssertEqual(fetchV2MasterPartSize(boostPartSize: 128 * self.kb, isStory: false, size: 200 * self.kb, tune: self.raisePartSize), 128 * self.kb)
        XCTAssertEqual(fetchV2MasterPendingParts(boostPendingParts: 6, size: nil, tune: self.raisePendingParts), 6)
    }

    // A story's part size is the policy's alone.
    func testAStoryKeepsThePoliciesPartSize() {
        XCTAssertEqual(fetchV2MasterPartSize(boostPartSize: 512 * self.kb, isStory: true, size: self.largeFile, tune: { _, _ in 1024 * 1024 }), 512 * self.kb)
    }

    // The policy's own boost never lowers what the features ask for, and the other way round.
    func testTheLargerOfPolicyAndTuningWins() {
        let maximum = JerkgramDownloadBoostPolicy.parameters(mode: .maximum, size: self.largeFile, isStory: false, fastDownloads: false, encrypted: false)

        XCTAssertEqual(maximum.partSize, 1024 * self.kb)
        XCTAssertEqual(maximum.maxPendingParts, 12)
        XCTAssertEqual(fetchV2MasterPartSize(boostPartSize: maximum.partSize, isStory: false, size: self.largeFile, tune: self.raisePartSize), 1024 * self.kb)
        XCTAssertEqual(fetchV2MasterPendingParts(boostPendingParts: maximum.maxPendingParts, size: self.largeFile, tune: self.raisePendingParts), 12)
    }

    // The policy's switch from off to medium must not undo the features' tuning of a running download: both paths use the same functions.
    func testTheStartAndAModeChangeResolveTheSameWay() {
        let off = JerkgramDownloadBoostPolicy.parameters(mode: .off, size: self.largeFile, isStory: false, fastDownloads: false, encrypted: false)
        let medium = JerkgramDownloadBoostPolicy.parameters(mode: .medium, size: self.largeFile, isStory: false, fastDownloads: false, encrypted: false)

        let atStart = fetchV2MasterPartSize(boostPartSize: off.partSize, isStory: false, size: self.largeFile, tune: self.raisePartSize)
        let afterChange = fetchV2MasterPartSize(boostPartSize: medium.partSize, isStory: false, size: self.largeFile, tune: self.raisePartSize)
        XCTAssertGreaterThanOrEqual(afterChange, atStart)
        XCTAssertGreaterThanOrEqual(fetchV2MasterPendingParts(boostPendingParts: medium.maxPendingParts, size: self.largeFile, tune: self.raisePendingParts), fetchV2MasterPendingParts(boostPendingParts: off.maxPendingParts, size: self.largeFile, tune: self.raisePendingParts))
    }
}
