from datetime import datetime, timezone
from zoneinfo import ZoneInfo

import pytest

from kr_stock_wiki.evidence import EvidenceRecord, EvidenceSource, VerificationStatus
from kr_stock_wiki.llm_wiki import ClaimCandidate, ClaimLedger, ClaimRecord, PolicySnapshot, SourceManifestEntry


def _dart_evidence() -> EvidenceRecord:
    return EvidenceRecord(
        source=EvidenceSource.DART,
        evidence_id="dart:20260725000001",
        canonical_event_id="event:dart:20260725000001",
        kind="material-disclosure",
        company_name="테스트회사",
        title="주요사항보고서",
        source_url="https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20260725000001",
        published_date=datetime(2026, 7, 25, tzinfo=ZoneInfo("Asia/Seoul")).date(),
        fetched_at=datetime(2026, 7, 25, 7, 10, tzinfo=ZoneInfo("Asia/Seoul")),
        verification=VerificationStatus.OFFICIAL,
        ticker="005930",
        raw={"must_not": "enter manifest"},
    )


def test_official_dart_evidence_creates_policy_bound_raw_free_claim_candidate():
    policy = PolicySnapshot.approved(source=EvidenceSource.DART, route_id="dart-api")
    manifest = SourceManifestEntry.from_evidence(_dart_evidence(), policy)
    candidate = ClaimCandidate.from_manifest(
        manifest, statement="테스트회사가 주요사항보고서를 공시했다."
    )

    assert manifest.source_revision_id == "dart:20260725000001"
    assert manifest.canonical_event_id == "event:dart:20260725000001"
    assert manifest.policy_snapshot_id == policy.policy_snapshot_id
    assert manifest.content_fingerprint
    assert not hasattr(manifest, "raw")
    assert candidate.source_policy_bindings == ((manifest.source_revision_id, policy.policy_snapshot_id),)


def test_unapproved_policy_snapshot_is_rejected():
    unapproved = PolicySnapshot(
        source=EvidenceSource.DART,
        route_id="dart-api",
        is_approved=False,
        policy_snapshot_id="snapshot-blocked",
    )

    with pytest.raises(ValueError, match="approved matching policy"):
        SourceManifestEntry.from_evidence(_dart_evidence(), unapproved)


def test_wrong_source_policy_snapshot_is_rejected():
    wrong_source_policy = PolicySnapshot.approved(
        source=EvidenceSource.KRX,
        route_id="krx-daily",
    )

    with pytest.raises(ValueError, match="approved matching policy"):
        SourceManifestEntry.from_evidence(_dart_evidence(), wrong_source_policy)


def test_dart_evidence_must_be_official():
    unofficial = EvidenceRecord(
        source=EvidenceSource.DART,
        evidence_id="dart:20260725000001",
        canonical_event_id="event:dart:20260725000001",
        kind="material-disclosure",
        company_name="테스트회사",
        title="주요사항보고서",
        source_url="https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20260725000001",
        published_date=datetime(2026, 7, 25, tzinfo=ZoneInfo("Asia/Seoul")).date(),
        fetched_at=datetime(2026, 7, 25, 7, 10, tzinfo=ZoneInfo("Asia/Seoul")),
        verification=VerificationStatus.UNVERIFIED,
        ticker="005930",
        raw={"must_not": "enter manifest"},
    )

    with pytest.raises(ValueError, match="only official DART evidence"):
        SourceManifestEntry.from_evidence(
            unofficial,
            PolicySnapshot.approved(source=EvidenceSource.DART, route_id="dart-api"),
        )


def test_claim_candidate_requires_non_empty_statement():
    policy = PolicySnapshot.approved(source=EvidenceSource.DART, route_id="dart-api")
    manifest = SourceManifestEntry.from_evidence(_dart_evidence(), policy)

    with pytest.raises(ValueError, match="claim statement"):
        ClaimCandidate.from_manifest(manifest, statement="   ")


def test_claim_ledger_roundtrips_jsonl_payload():
    policy = PolicySnapshot.approved(source=EvidenceSource.DART, route_id="dart-api")
    manifest = SourceManifestEntry.from_evidence(_dart_evidence(), policy)
    candidate = ClaimCandidate.from_manifest(
        manifest, statement="장중 이전 공지에서 실적 가이던스 개선 언급"
    )
    record = ClaimRecord.for_manifest(
        manifest,
        candidate,
        created_at=datetime(2026, 7, 25, 8, 0, tzinfo=timezone.utc),
    )
    ledger = ClaimLedger((record,)).to_jsonl()

    loaded = ClaimLedger.from_jsonl(ledger)
    assert len(loaded.records) == 1
    assert loaded.records[0].claim.statement == candidate.statement
    assert loaded.records[0].manifest.source_revision_id == manifest.source_revision_id
    assert not hasattr(loaded.records[0].manifest, "raw")


def test_claim_ledger_rejects_manifest_binding_mismatch():
    policy = PolicySnapshot.approved(source=EvidenceSource.DART, route_id="dart-api")
    manifest = SourceManifestEntry.from_evidence(_dart_evidence(), policy)
    bad_candidate = ClaimCandidate(
        statement="일부 부정확한 주장",
        source_policy_bindings=(("other-revision", "other-snapshot"),),
    )
    bad_record = ClaimRecord(
        manifest=manifest,
        claim=bad_candidate,
        created_at=datetime(2026, 7, 25, 8, 1, tzinfo=timezone.utc),
    )

    with pytest.raises(ValueError, match="binding"):
        ClaimLedger((bad_record,))
