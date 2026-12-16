import sqlite3

DB_FILE = "memory.db"

def connect_db():
    """Connect to the SQLite database."""
    return sqlite3.connect(DB_FILE)

def setup():
    with connect_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS memories (
                user_id TEXT NOT NULL,
                repo TEXT NOT NULL,
                thread_id TEXT NOT NULL,
                kind TEXT NOT NULL,
                memory_key TEXT NOT NULL,
                value TEXT NOT NULL,
                PRIMARY KEY (user_id, repo, thread_id, kind, memory_key)
            )
        """)


def save_memory(user_id, repo, thread_id, kind, memory_key, value):
    """Save a memory to the database."""
    with connect_db() as db:
        db.execute("""
            INSERT OR REPLACE INTO memories (user_id, repo, thread_id, kind, memory_key, value)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (user_id, repo, thread_id, kind, memory_key, value))



def get_context(user_id, repo, thread_id):
    print(user_id, repo, thread_id)
    with connect_db() as db:
        rows = db.execute("""
            SELECT kind, memory_key, value
            FROM memories
            WHERE user_id = ? 
            AND repo = ?
            AND(
                    (kind = 'instruction' AND thread_id = ?)
                    OR
                    (kind = 'preference' AND thread_id = '*')
              )
        """, (user_id, repo, thread_id)).fetchall()

        return {f"{kind}:{memory_key}": value for kind, memory_key, value in rows}
    

if __name__ == "__main__":
    setup()

    # Asha asks for this instructions in T1 only.
    save_memory("asha", "shop", "T1", "instruction", "summary_style", "keep this summary short and concise")

    # Asha explicitly asks to save this preference for future shop reviews.
    save_memory("asha", "shop", "*", "preference",
                "review_format", "Use bullet points")

    print("T1 context:")
    print(get_context("asha", "shop", "T1"))

    print("\nT2 context:")
    print(get_context("asha", "shop", "T2"))