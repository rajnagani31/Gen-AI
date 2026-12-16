# Handle conflicting preferences, duplicate events and delete propagation.


import sqlite3

DB = "preferences_conflict.db"

cache = {}  # In-memory cache to store preferences

def initialize_db():
    with sqlite3.connect(DB) as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS preferences_conflict (
                user_id TEXT NOT NULL,
                repo_id TEXT NOT NULL,
                key TEXT NOT NULL,
                value TEXT NOT NULL,
                source TEXT NOT NULL,
                version INTEGER NOT NULL DEFAULT 1,
                is_deleted INTEGER NOT NULL DEFAULT 0,

                PRIMARY KEY (user_id, repo_id, key)
            );

            CREATE TABLE IF NOT EXISTS processed_events (
                event_id TEXT PRIMARY KEY,
                processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)


def save_preference(event_id, user_id, repo_id, key, value, expected_version=0, source = "user"):
    try:
        with sqlite3.connect(DB) as conn:
            event = conn.execute("""
                INSERT INTO processed_events (event_id)
                VALUES (?)
                ON CONFLICT(event_id) DO NOTHING
            """, (event_id,)
            
            )
        
            if event.rowcount == 0:
                return "DUPLICATE_EVENT"
            
            if expected_version == 0:
                result = conn.execute("""
                    INSERT INTO preferences_conflict (
                        user_id, repo_id, key, value, source
                    )
                    VALUES (?, ?, ?, ?, ?)
                    ON CONFLICT(user_id, repo_id, key)
                    DO NOTHING
                """, (user_id, repo_id, key, value, source))

            else:
                result = conn.execute("""
                    UPDATE preferences_conflict
                    SET value = ?,
                        source = ?,
                        version = version + 1
                    WHERE user_id = ?
                    AND repo_id = ?
                    AND key = ?
                    AND version = ?
                    AND is_deleted = 0
                """, (
                    value, source, user_id,
                    repo_id, key, expected_version
                ))  
                        
            if result.rowcount == 0:
                raise ValueError("VERSION_CONFLICT")
            
    except ValueError as ve:
        return str(ve)
    
    cache.pop((user_id, repo_id, key), None)

    return "SUCCESS"



def get_preference(user_id, repo_id, key):
    cache_key = (user_id, repo_id, key)
    if cache_key in cache:
        print("[CACHE HIT]")
        return cache[cache_key].copy()

    with sqlite3.connect(DB) as conn:
        conn.row_factory = sqlite3.Row

        cursor = conn.execute("""
            SELECT value, source, version FROM preferences_conflict
            WHERE user_id = ? AND repo_id = ? AND key = ? AND is_deleted = 0
        """, (user_id, repo_id, key))
        row = cursor.fetchone()

        if row:
            result = dict(row)
            cache[cache_key] = result

            return result.copy()

        return None
        

def delete_preference(user_id, repo_id, key):
    with sqlite3.connect(DB) as conn:
        result = conn.execute("""
            UPDATE preferences_conflict
            SET is_deleted = 1,
                version = version + 1
            WHERE user_id = ?
              AND repo_id = ?
              AND key = ?
              AND is_deleted = 0
        """, (user_id, repo_id, key))

    cache.pop((user_id, repo_id, key), None)

    return result.rowcount > 0
    
def reset_state():
    with sqlite3.connect(DB) as conn:
        conn.execute("DELETE FROM preferences_conflict")
        conn.execute("DELETE FROM processed_events")

    cache.clear()


def test_m5():
    print("\n===== M5: Duplicate Events =====")

    # Create initial preference
    print(save_preference(
        "evt_001", "asha", "shop",
        "review_format", "bullets"
    ))

    # Update preference
    print(save_preference(
        "evt_002", "asha", "shop",
        "review_format", "table",
        expected_version=1
    ))

    # Simulate retry of the same event
    print(save_preference(
        "evt_003", "asha", "shop",
        "review_format", "bullets",
        expected_version=1
    ))

    preference = get_preference(
        "asha", "shop", "review_format"
    )

    print("[preference]", preference)

    with sqlite3.connect(DB) as conn:
        count = conn.execute("""
            SELECT COUNT(*)
            FROM preferences_conflict
            WHERE user_id = 'asha'
            AND repo_id = 'shop'
            AND key = 'review_format'
            AND is_deleted = 0
        """).fetchone()[0]

        assert count == 1
        assert preference["value"] == "table" # type: ignore
        assert preference["version"] == 2 # type: ignore

        print("M5 PASSED")    

def test_m6():
    print("\n===== M6: Delete Propagation =====")

    save_preference(
        "evt_003", "asha", "shop",
        "review_format", "bullets"
    )

    # First read loads memory into cache
    print("First read:")
    print(get_preference(
        "asha", "shop", "review_format"
    ))

    # Second read retrieves memory from cache
    print("\nSecond read:")
    print(get_preference(
        "asha", "shop", "review_format"
    ))

    print("\nCache before delete:", cache)

    # Delete memory
    delete_preference(
        "asha", "shop", "review_format"
    )

    print("Cache after delete:", cache)

    # Simulate retrieval from a new agent session
    preference = get_preference(
        "asha", "shop", "review_format"
    )

    print("Preference after delete:", preference)

    assert preference is None
    assert ("asha", "shop", "review_format") not in cache

    print("M6 PASSED")


if __name__ == '__main__':
    initialize_db()
    reset_state()
    test_m5()
    # test_m6()
