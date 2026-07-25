from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from json import dumps
import pytest

from kr_stock_wiki.evidence import EvidenceRecord, EvidenceSource, VerificationStatus
from kr_stock_wiki.llm_wiki import ClaimCandidate, ClaimLedger, ClaimRecord, PolicySnapshot, SourceManifestEntry
from kr_stock_wiki.collectors.dart import DartClient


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



def test_claim_ledger_append_only_jsonl_sink_smoke(tmp_path: Path) -> None:
    policy = PolicySnapshot.approved(source=EvidenceSource.DART, route_id="dart-api")
    manifest = SourceManifestEntry.from_evidence(_dart_evidence(), policy)
    candidate = ClaimCandidate.from_manifest(
        manifest, statement="1분기 실적 가이던스가 상향 조정됨"
    )
    record = ClaimRecord.for_manifest(
        manifest,
        candidate,
        created_at=datetime(2026, 7, 25, 8, 30, tzinfo=timezone.utc),
    )

    claim_sink = tmp_path / "build" / "llm" / "trace" / "claim-ledger.jsonl"
    ClaimLedger((record,)).append_to_jsonl_file(claim_sink)

    loaded = ClaimLedger.from_jsonl_file(claim_sink)
    assert len(loaded.records) == 1
    assert loaded.records[0].claim.statement == record.claim.statement
    assert loaded.records[0].manifest.source_revision_id == manifest.source_revision_id


def test_claim_ledger_replay_rejects_invalid_binding_entry(tmp_path: Path) -> None:
    policy = PolicySnapshot.approved(source=EvidenceSource.DART, route_id="dart-api")
    manifest = SourceManifestEntry.from_evidence(_dart_evidence(), policy)
    invalid_payload = {
        "created_at": "2026-07-25T09:00:00+00:00",
        "manifest": {
            "source_revision_id": manifest.source_revision_id,
            "canonical_event_id": manifest.canonical_event_id,
            "policy_snapshot_id": manifest.policy_snapshot_id,
            "content_fingerprint": manifest.content_fingerprint,
        },
        "claim": {
            "statement": "bad binding line",
            "source_policy_bindings": [["other-revision", "other-snapshot"]],
        },
    }
    path = tmp_path / "build" / "llm" / "trace" / "claim-ledger.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        dumps(
            {
                "created_at": "2026-07-25T08:00:00+00:00",
                "manifest": {
                    "source_revision_id": "other-revision",
                    "canonical_event_id": "other-event",
                    "policy_snapshot_id": "other-snapshot",
                    "content_fingerprint": "hash",
                },
                "claim": {
                    "statement": "invalid",
                    "source_policy_bindings": [["other-revision", "other-snapshot"]],
                },
            }
        )
        + "\n",
        encoding="utf-8",
    )
    path.write_text(path.read_text(encoding="utf-8") + dumps(invalid_payload) + "\n", encoding="utf-8")

    with pytest.raises(ValueError, match="binding"):
        ClaimLedger.from_jsonl_file(path)



def test_e2e_replay_smoke_from_collector_shape(tmp_path: Path) -> None:
    collected_at = datetime(2026, 7, 18, 6, 55, tzinfo=ZoneInfo("Asia/Seoul"))
    payload = dumps(
        {
            "status": "000",
            "message": "normal",
            "total_page": 1,
            "page_no": 1,
            "list": [
                {
                    "corp_cls": "Y",
                    "corp_name": "테크놀로지그룹",
                    "corp_code": "00126380",
                    "stock_code": "005930",
                    "report_nm": "주요사항보고서",
                    "rcept_no": "20260718000121",
                    "flr_nm": "기반",
                    "rcept_dt": "20260718",
                    "rm": "",
                },
                {
                    "corp_cls": "Y",
                    "corp_name": "테크놀로지그룹",
                    "corp_code": "00126380",
                    "stock_code": "005380",
                    "report_nm": "[첨부정정] 반기보고서",
                    "rcept_no": "20260718000122",
                    "flr_nm": "기반",
                    "rcept_dt": "20260718",
                    "rm": "정",
                },
            ],
        }
    ).encode()

    def transport(_url: str, _timeout: float) -> bytes:
        return payload

    records = DartClient(
        api_key="k" * 40,
        transport=transport,
        clock=lambda: collected_at,
    ).search(collected_at.date(), collected_at.date(), corp_code="00126380")

    policy = PolicySnapshot.approved(source=EvidenceSource.DART, route_id="dart-api")
    ledger = ClaimLedger()
    for record in records:
        manifest = SourceManifestEntry.from_evidence(record, policy)
        candidate = ClaimCandidate.from_manifest(
            manifest,
            statement=f"공시 이벤트: {record.evidence_id}",
        )
        ledger = ledger.append(
            ClaimRecord.for_manifest(
                manifest,
                candidate,
                created_at=record.fetched_at,
            )
        )

    ledger_path = tmp_path / "build" / "llm" / "trace" / "claim-ledger-smoke.jsonl"
    ledger.append_to_jsonl_file(ledger_path)

    replayed = ClaimLedger.from_jsonl_file(ledger_path)
    assert len(replayed.records) == 2
    assert {entry.manifest.source_revision_id for entry in replayed.records} == {
        "dart:20260718000121",
        "dart:20260718000122",
    }
    assert {entry.claim.statement for entry in replayed.records} == {
        "공시 이벤트: dart:20260718000121",
        "공시 이벤트: dart:20260718000122",
    }
