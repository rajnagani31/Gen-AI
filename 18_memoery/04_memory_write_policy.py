import sqlite3
from datetime import datetime, timedelta, timezone

class FakeClock:

    def __init__(self):
        self.current_time = datetime.now(timezone.utc)

    def now(self):
        return self.current_time
    
    def advance(self,minutes: int):
        self.current_time += timedelta(minutes=minutes)

class MemoryService:
    DB = "memory_write_policy.db"

    def __init__(self, clock):
        self.clock = clock
        self.conn = sqlite3.connect(self.DB) # type:ignore
        self.conn.row_factory = sqlite3.Row
        self.create_tables()

    
    def create_tables(self):
        self.conn.executescript("""
            CREATE TABLE IF NOT EXISTS preferences (
                user_id TEXT NOT NULL,
                repo TEXT NOT NULL,
                key TEXT NOT NULL,
                value TEXT NOT NULL,
                source TEXT NOT NULL,
                version INTEGER DEFAULT 1,
                expires_at REAL,
                PRIMARY KEY (user_id, repo, key)
            );

            CREATE TABLE IF NOT EXISTS processed_events (
                event_id TEXT PRIMARY KEY
            );

            CREATE TABLE IF NOT EXISTS thread_memory (
                user_id TEXT NOT NULL,
                repo TEXT NOT NULL,
                thread_id TEXT NOT NULL,
                value TEXT NOT NULL
            );
        """)

    def save_preference(
        self,
        user_id,
        repo,
        key,
        value,
        source,
        event_id,
        ttl_minutes=None
    ):
        # M8: Memory write security
        if source != "authenticated_user":
            raise PermissionError(
                "Unauthorized memory source"
            )

        expires_at = None

        if ttl_minutes is not None:
            expires_at = (
                self.clock.now()
                + timedelta(minutes=ttl_minutes)
            ).timestamp()

        with self.conn:
            # M5: Prevent duplicate event processing
            cursor = self.conn.execute("""
                INSERT OR IGNORE INTO processed_events
                (event_id) VALUES (?)
            """, (event_id,))

            if cursor.rowcount == 0:
                return False

            self.conn.execute("""
                INSERT INTO preferences (
                    user_id, repo, key, value,
                    source, expires_at
                )
                VALUES (?, ?, ?, ?, ?, ?)

                ON CONFLICT(user_id, repo, key)
                DO UPDATE SET
                    value = excluded.value,
                    source = excluded.source,
                    expires_at = excluded.expires_at,
                    version = preferences.version + 1
            """, (
                user_id, repo, key, value,
                source, expires_at
            ))

        return True


    def get_preference(self, user_id, repo, key):
        # M3, M4: User and repository isolation
        # M7: Expiration check
        row = self.conn.execute("""
            SELECT *
            FROM preferences
            WHERE user_id = ?
              AND repo = ?
              AND key = ?
              AND (
                  expires_at IS NULL
                  OR expires_at > ?
              )
        """, (
            user_id,
            repo,
            key,
            self.clock.now().timestamp()
        )).fetchone()

        return dict(row) if row else None
    
    def delete_preference(self, user_id, repo, key):
        with self.conn:
            self.conn.execute("""
                DELETE FROM preferences
                WHERE user_id = ?
                  AND repo = ?
                  AND key = ?
            """, (user_id, repo, key))


    def save_thread_memory(
        self, user_id, repo, thread_id, value
    ):
        with self.conn:
            self.conn.execute("""
                INSERT INTO thread_memory
                (user_id, repo, thread_id, value)
                VALUES (?, ?, ?, ?)
            """, (user_id, repo, thread_id, value))


    def get_thread_memory(self, user_id, repo, thread_id):
        rows = self.conn.execute("""
            SELECT *
            FROM thread_memory
            WHERE user_id = ?
              AND repo = ?
              AND thread_id = ?
        """, (user_id, repo, thread_id)).fetchall()

        return [row["value"] for row in rows]
    

    def close(self):
        self.conn.close()



def M7_memory_expiry_demo():


    clock = FakeClock()
    memory = MemoryService(clock)

    print("\n========== M7: Memory Expiry ==========")

    memory.save_preference(
        user_id="asha",
        repo="shop",
        key="review_format",
        value="bullet_points",
        source="authenticated_user",
        event_id="event-1",
        ttl_minutes=60
    )

    def observe_memory():
        result = memory.get_preference(
            "asha", "shop", "review_format"
        )

        print("Current time:", clock.now())
        print("Memory:", result)
        print("-" * 50)

    # Immediately after saving
    print("\n[0 Minutes]")
    observe_memory()

    # After 59 minutes
    clock.advance(minutes=59)

    print("\n[59 Minutes]")
    observe_memory()

    # After 60 minutes
    clock.advance(minutes=1)

    print("\n[60 Minutes]")
    observe_memory()

    # After 61 minutes
    clock.advance(minutes=1)

    print("\n[61 Minutes]")
    observe_memory()

    # Observe actual database records
    print("\n[Physical Database Records]")

    rows = memory.conn.execute(
        "SELECT * FROM preferences"
    ).fetchall()

    print([dict(row) for row in rows])

    memory.close()



def M8_memory_security_demo():

    clock = FakeClock()
    memory = MemoryService(clock)

    print("\n========== M8: Memory Security ==========")

    sources = [
        "pr_comment",
        "llm_guess",
        "authenticated_user"
    ]

    for index, source in enumerate(sources):

        print(f"\nSource: {source}")

        try:
            result = memory.save_preference(
                user_id="asha",
                repo="shop",
                key="review_format",
                value="bullet_points",
                source=source,
                event_id=f"event-{index}"
            )

            print("Write successful:", result)

        except PermissionError as error:
            print("Write rejected:", error)

        result = memory.get_preference(
            "asha", "shop", "review_format"
        )

        print("Retrieved memory:", result)
        print("-" * 50)

    print("\n[Final Database Records]")

    rows = memory.conn.execute(
        "SELECT * FROM preferences"
    ).fetchall()

    print([dict(row) for row in rows])

    memory.close()


if __name__ == "__main__":
    M7_memory_expiry_demo()
    # M8_memory_security_demo()