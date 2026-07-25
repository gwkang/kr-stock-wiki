from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from json import dumps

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

    @classmethod
    def from_manifest(cls, manifest: SourceManifestEntry, *, statement: str) -> ClaimCandidate:
        if not statement.strip():
            raise ValueError("claim statement must not be empty")
        return cls(statement, ((manifest.source_revision_id, manifest.policy_snapshot_id),))
