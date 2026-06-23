"""SQLite-backed persistence for obligations, policy mappings, and gaps.

This is the materialized spine of the project: obligations live here as durable
rows, independent of any question or LLM call at read time.
"""

import json
import sqlite3
from pathlib import Path

from covenant.config import DB_PATH
from covenant.schemas import Citation, Gap, Obligation, PolicyMapping, PolicySpan

_SCHEMA_PATH = Path(__file__).with_name("schema.sql")


class Store:
    def __init__(self, db_path: Path = DB_PATH):
        self.db_path = Path(db_path)
        # check_same_thread=False: Streamlit's dashboard caches a Store across
        # reruns that can land on different threads. The dashboard is
        # read-mostly from one user, so cross-thread access here is safe.
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._init_schema()

    def _init_schema(self) -> None:
        self.conn.executescript(_SCHEMA_PATH.read_text())
        self.conn.commit()

    def close(self) -> None:
        self.conn.close()

    def __enter__(self) -> "Store":
        return self

    def __exit__(self, *exc_info) -> None:
        self.close()

    # --- obligations ---

    def upsert_obligation(self, obligation: Obligation) -> None:
        c = obligation.citation
        self.conn.execute(
            """
            INSERT INTO obligations (
                id, source, section, subsection, char_start, char_end,
                verbatim_text, actor, modality, trigger, action, deadline,
                obligation_type, normalized_statement
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                source=excluded.source, section=excluded.section,
                subsection=excluded.subsection, char_start=excluded.char_start,
                char_end=excluded.char_end, verbatim_text=excluded.verbatim_text,
                actor=excluded.actor, modality=excluded.modality,
                trigger=excluded.trigger, action=excluded.action,
                deadline=excluded.deadline, obligation_type=excluded.obligation_type,
                normalized_statement=excluded.normalized_statement
            """,
            (
                obligation.id,
                c.source,
                c.section,
                c.subsection,
                c.char_start,
                c.char_end,
                obligation.verbatim_text,
                obligation.actor,
                obligation.modality,
                obligation.trigger,
                obligation.action,
                obligation.deadline,
                obligation.obligation_type,
                obligation.normalized_statement,
            ),
        )
        self.conn.commit()

    def get_obligation(self, obligation_id: str) -> Obligation | None:
        row = self.conn.execute(
            "SELECT * FROM obligations WHERE id = ?", (obligation_id,)
        ).fetchone()
        return self._row_to_obligation(row) if row else None

    def list_obligations(self) -> list[Obligation]:
        rows = self.conn.execute("SELECT * FROM obligations ORDER BY id").fetchall()
        return [self._row_to_obligation(r) for r in rows]

    def count_obligations(self) -> int:
        return self.conn.execute("SELECT COUNT(*) FROM obligations").fetchone()[0]

    @staticmethod
    def _row_to_obligation(row: sqlite3.Row) -> Obligation:
        return Obligation(
            id=row["id"],
            citation=Citation(
                source=row["source"],
                section=row["section"],
                subsection=row["subsection"],
                char_start=row["char_start"],
                char_end=row["char_end"],
            ),
            verbatim_text=row["verbatim_text"],
            actor=row["actor"],
            modality=row["modality"],
            trigger=row["trigger"],
            action=row["action"],
            deadline=row["deadline"],
            obligation_type=row["obligation_type"],
            normalized_statement=row["normalized_statement"],
        )

    # --- policy mappings ---

    def upsert_policy_mapping(self, mapping: PolicyMapping) -> None:
        self.conn.execute(
            """
            INSERT INTO policy_mappings (obligation_id, coverage, confidence, rationale)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(obligation_id) DO UPDATE SET
                coverage=excluded.coverage, confidence=excluded.confidence,
                rationale=excluded.rationale
            """,
            (mapping.obligation_id, mapping.coverage, mapping.confidence, mapping.rationale),
        )
        self.conn.execute(
            "DELETE FROM policy_evidence WHERE obligation_id = ?", (mapping.obligation_id,)
        )
        for span in mapping.policy_evidence:
            self.conn.execute(
                """
                INSERT INTO policy_evidence (obligation_id, doc_id, char_start, char_end, text)
                VALUES (?, ?, ?, ?, ?)
                """,
                (mapping.obligation_id, span.doc_id, span.char_start, span.char_end, span.text),
            )
        self.conn.commit()

    def get_policy_mapping(self, obligation_id: str) -> PolicyMapping | None:
        row = self.conn.execute(
            "SELECT * FROM policy_mappings WHERE obligation_id = ?", (obligation_id,)
        ).fetchone()
        if not row:
            return None
        evidence_rows = self.conn.execute(
            "SELECT * FROM policy_evidence WHERE obligation_id = ?", (obligation_id,)
        ).fetchall()
        return PolicyMapping(
            obligation_id=row["obligation_id"],
            coverage=row["coverage"],
            confidence=row["confidence"],
            rationale=row["rationale"],
            policy_evidence=[
                PolicySpan(
                    doc_id=e["doc_id"],
                    char_start=e["char_start"],
                    char_end=e["char_end"],
                    text=e["text"],
                )
                for e in evidence_rows
            ],
        )

    def list_policy_mappings(self) -> list[PolicyMapping]:
        ids = [r[0] for r in self.conn.execute("SELECT obligation_id FROM policy_mappings")]
        return [self.get_policy_mapping(i) for i in ids]

    # --- gaps ---

    def upsert_gap(self, gap: Gap) -> None:
        self.conn.execute(
            """
            INSERT INTO gaps (obligation_id, gap_type, severity, detail)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(obligation_id) DO UPDATE SET
                gap_type=excluded.gap_type, severity=excluded.severity, detail=excluded.detail
            """,
            (gap.obligation_id, gap.gap_type, gap.severity, gap.detail),
        )
        self.conn.commit()

    def list_gaps(self) -> list[Gap]:
        rows = self.conn.execute("SELECT * FROM gaps ORDER BY obligation_id").fetchall()
        return [
            Gap(
                obligation_id=r["obligation_id"],
                gap_type=r["gap_type"],
                severity=r["severity"],
                detail=r["detail"],
            )
            for r in rows
        ]

    # --- JSON mirror (for diffability) ---

    def mirror_to_json(self, json_path: Path) -> None:
        payload = {
            "obligations": [o.model_dump() for o in self.list_obligations()],
            "policy_mappings": [m.model_dump() for m in self.list_policy_mappings()],
            "gaps": [g.model_dump() for g in self.list_gaps()],
        }
        Path(json_path).write_text(json.dumps(payload, indent=2))
