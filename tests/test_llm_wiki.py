from datetime import datetime
from zoneinfo import ZoneInfo

from kr_stock_wiki.evidence import EvidenceRecord, EvidenceSource, VerificationStatus
from kr_stock_wiki.llm_wiki import ClaimCandidate, PolicySnapshot, SourceManifestEntry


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
    candidate = ClaimCandidate.from_manifest(manifest, statement="테스트회사가 주요사항보고서를 공시했다.")

    assert manifest.source_revision_id == "dart:20260725000001"
    assert manifest.canonical_event_id == "event:dart:20260725000001"
    assert manifest.policy_snapshot_id == policy.policy_snapshot_id
    assert manifest.content_fingerprint
    assert not hasattr(manifest, "raw")
    assert candidate.source_policy_bindings == ((manifest.source_revision_id, policy.policy_snapshot_id),)
