from __future__ import annotations

from dataclasses import dataclass
import os
from hashlib import sha256
from json import dumps, loads
from datetime import datetime
from pathlib import Path

from .evidence import EvidenceRecord, EvidenceSource, VerificationStatus


@dataclass(frozen=True)
class PolicySnapshot:
    source: EvidenceSource
    route_id: str
    is_approved: bool
    policy_snapshot_id: str

    @classmethod
    def approved(cls, *, source: EvidenceSource, route_id: str) -> PolicySnapshot:
        material = dumps(
            {"source": source.value, "route_id": route_id, "approved": True},
            sort_keys=True,
            separators=(",", ":"),
        )
        return cls(source, route_id, True, sha256(material.encode()).hexdigest())


@dataclass(frozen=True)
class SourceManifestEntry:
    source_revision_id: str
    canonical_event_id: str
    policy_snapshot_id: str
    content_fingerprint: str

    @classmethod
    def from_evidence(cls, evidence: EvidenceRecord, policy: PolicySnapshot) -> SourceManifestEntry:
        if not policy.is_approved or policy.source is not evidence.source:
            raise ValueError("evidence requires an approved matching policy snapshot")
        if evidence.source is not EvidenceSource.DART or evidence.verification is not VerificationStatus.OFFICIAL:
            raise ValueError("only official DART evidence is admitted in this tracer bullet")
        material = dumps(
            {"id": evidence.evidence_id, "event": evidence.canonical_event_id,
             "url": evidence.source_url, "published": evidence.published_date.isoformat(),
             "fetched": evidence.fetched_at.isoformat(), "policy": policy.policy_snapshot_id},
            sort_keys=True, separators=(",", ":"),
        )
        return cls(evidence.evidence_id, evidence.canonical_event_id, policy.policy_snapshot_id, sha256(material.encode()).hexdigest())


@dataclass(frozen=True)
class ClaimCandidate:
    statement: str
    source_policy_bindings: tuple[tuple[str, str], ...]

    def has_binding(self, source_revision_id: str, policy_snapshot_id: str) -> bool:
        return (source_revision_id, policy_snapshot_id) in self.source_policy_bindings

    @classmethod
    def from_manifest(cls, manifest: SourceManifestEntry, *, statement: str) -> ClaimCandidate:
        if not statement.strip():
            raise ValueError("claim statement must not be empty")
        return cls(statement, ((manifest.source_revision_id, manifest.policy_snapshot_id),))


@dataclass(frozen=True)
class ClaimRecord:
    claim: ClaimCandidate
    manifest: SourceManifestEntry
    created_at: datetime

    @classmethod
    def for_manifest(
        cls,
        manifest: SourceManifestEntry,
        claim: ClaimCandidate,
        *,
        created_at: datetime,
    ) -> "ClaimRecord":
        if not claim.has_binding(manifest.source_revision_id, manifest.policy_snapshot_id):
            raise ValueError("claim has no binding for manifest source/policy")
        return cls(claim=claim, manifest=manifest, created_at=created_at)

    def to_dict(self) -> dict[str, object]:
        return {
            "created_at": self.created_at.isoformat(),
            "manifest": {
                "source_revision_id": self.manifest.source_revision_id,
                "canonical_event_id": self.manifest.canonical_event_id,
                "policy_snapshot_id": self.manifest.policy_snapshot_id,
                "content_fingerprint": self.manifest.content_fingerprint,
            },
            "claim": {
                "statement": self.claim.statement,
                "source_policy_bindings": list(self.claim.source_policy_bindings),
            },
        }

    @classmethod
    def from_dict(cls, payload: dict[str, object]) -> "ClaimRecord":
        manifest = payload.get("manifest")
        claim = payload.get("claim")
        if not isinstance(manifest, dict) or not isinstance(claim, dict):
            raise TypeError("invalid claim record payload")

        statement = claim.get("statement")
        if not isinstance(statement, str) or not statement.strip():
            raise ValueError("claim record is missing statement")

        raw_bindings = claim.get("source_policy_bindings")
        if not isinstance(raw_bindings, list):
            raise ValueError("claim record has invalid source_policy_bindings")

        normalized_bindings: list[tuple[str, str]] = []
        for item in raw_bindings:
            if not isinstance(item, (list, tuple)):
                continue
            if len(item) != 2:
                continue
            revision_id, snapshot_id = item
            if not isinstance(revision_id, str) or not isinstance(snapshot_id, str):
                continue
            normalized_bindings.append((revision_id, snapshot_id))

        if not normalized_bindings:
            raise ValueError("claim record has no valid source_policy_bindings")

        candidate = ClaimCandidate(
            statement=statement,
            source_policy_bindings=tuple(normalized_bindings),
        )

        source_revision_id = manifest.get("source_revision_id")
        canonical_event_id = manifest.get("canonical_event_id")
        policy_snapshot_id = manifest.get("policy_snapshot_id")
        content_fingerprint = manifest.get("content_fingerprint")
        if not (
            isinstance(source_revision_id, str)
            and isinstance(canonical_event_id, str)
            and isinstance(policy_snapshot_id, str)
            and isinstance(content_fingerprint, str)
        ):
            raise ValueError("claim record has invalid manifest")

        manifest_entry = SourceManifestEntry(
            source_revision_id=source_revision_id,
            canonical_event_id=canonical_event_id,
            policy_snapshot_id=policy_snapshot_id,
            content_fingerprint=content_fingerprint,
        )

        created_at = payload.get("created_at")
        if not isinstance(created_at, str):
            raise ValueError("claim record has invalid created_at")

        return cls(
            claim=candidate,
            manifest=manifest_entry,
            created_at=datetime.fromisoformat(created_at),
        )


@dataclass(frozen=True)
class ClaimLedger:
    records: tuple[ClaimRecord, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, "records", tuple(self.records))
        for record in self.records:
            self._assert_record_binding(record)

    @staticmethod
    def _assert_record_binding(record: ClaimRecord) -> None:
        if not record.claim.has_binding(record.manifest.source_revision_id, record.manifest.policy_snapshot_id):
            raise ValueError("claim record has invalid source/policy binding")

    def append(self, record: ClaimRecord) -> "ClaimLedger":
        self._assert_record_binding(record)
        return ClaimLedger(self.records + (record,))

    def to_jsonl(self) -> str:
        return "\n".join(
            dumps(record.to_dict(), sort_keys=True, separators=(",", ":"))
            for record in self.records
        )

    def append_to_jsonl_file(self, path: Path) -> None:
        payload = self.to_jsonl()
        if not payload:
            return

        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        lines = payload.splitlines()
        existing = path.exists() and path.stat().st_size > 0

        with path.open("a", encoding="utf-8") as stream:
            if existing:
                stream.write("\n")
            stream.write("\n".join(lines))
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())

    @classmethod
    def from_jsonl(cls, text: str) -> "ClaimLedger":
        if not text:
            return cls()
        return cls(tuple(ClaimRecord.from_dict(loads(line)) for line in text.splitlines() if line.strip()))

    @classmethod
    def from_jsonl_file(cls, path: Path) -> "ClaimLedger":
        path = Path(path)
        if not path.exists() or path.stat().st_size == 0:
            return cls()
        return cls.from_jsonl(path.read_text(encoding="utf-8"))
