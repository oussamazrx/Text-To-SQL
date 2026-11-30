import sqlite3


def build_schema_text(db_path, max_enum=15):
    """Read any SQLite database and describe it: tables, columns, keys, sample values."""
    conn = sqlite3.connect(db_path)
    tables = [r[0] for r in conn.execute(
        "SELECT name FROM sqlite_master "
        "WHERE type IN ('table','view') AND name NOT LIKE 'sqlite_%'"
    )]
    out = []
    for t in tables:
        cols = conn.execute(f'PRAGMA table_info("{t}")').fetchall()
        fks = conn.execute(f'PRAGMA foreign_key_list("{t}")').fetchall()
        count = conn.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0]
        out.append(f"TABLE {t} ({count} rows)")
        for _, name, ctype, _, _, pk in cols:
            line = f"  - {name} {ctype}" + (" [PRIMARY KEY]" if pk else "")
            try:
                n = conn.execute(f'SELECT COUNT(DISTINCT "{name}") FROM "{t}"').fetchone()[0]
                if n and n <= max_enum and not pk:
                    vals = [str(r[0]) for r in conn.execute(
                        f'SELECT DISTINCT "{name}" FROM "{t}" WHERE "{name}" IS NOT NULL')]
                    line += f"  values: {vals}"
                else:
                    ex = [str(r[0]) for r in conn.execute(
                        f'SELECT "{name}" FROM "{t}" WHERE "{name}" IS NOT NULL LIMIT 2')]
                    line += f"  e.g. {ex}"
            except sqlite3.Error:
                pass
            out.append(line)
        for fk in fks:
            out.append(f"  - RELATION: {t}.{fk[3]} -> {fk[2]}.{fk[4]}")
        out.append("")
    conn.close()
    return "\n".join(out)