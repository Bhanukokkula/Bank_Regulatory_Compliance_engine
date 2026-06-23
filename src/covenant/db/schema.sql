CREATE TABLE IF NOT EXISTS obligations (
    id TEXT PRIMARY KEY,
    source TEXT NOT NULL,
    section TEXT NOT NULL,
    subsection TEXT,
    char_start INTEGER NOT NULL,
    char_end INTEGER NOT NULL,
    verbatim_text TEXT NOT NULL,
    actor TEXT NOT NULL,
    modality TEXT NOT NULL,
    trigger TEXT,
    action TEXT NOT NULL,
    deadline TEXT,
    obligation_type TEXT NOT NULL,
    normalized_statement TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS policy_mappings (
    obligation_id TEXT PRIMARY KEY,
    coverage TEXT NOT NULL,
    confidence REAL NOT NULL,
    rationale TEXT NOT NULL,
    FOREIGN KEY (obligation_id) REFERENCES obligations (id)
);

CREATE TABLE IF NOT EXISTS policy_evidence (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    obligation_id TEXT NOT NULL,
    doc_id TEXT NOT NULL,
    char_start INTEGER NOT NULL,
    char_end INTEGER NOT NULL,
    text TEXT NOT NULL,
    FOREIGN KEY (obligation_id) REFERENCES policy_mappings (obligation_id)
);

CREATE TABLE IF NOT EXISTS gaps (
    obligation_id TEXT PRIMARY KEY,
    gap_type TEXT NOT NULL,
    severity TEXT NOT NULL,
    detail TEXT NOT NULL,
    FOREIGN KEY (obligation_id) REFERENCES obligations (id)
);
