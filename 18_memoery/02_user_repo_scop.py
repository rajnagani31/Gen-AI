import sqlite3

DB = "user_repo.db"


def initialize_dv():
    with sqlite3.connect(DB) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS prefrences (
                user_id TEXT NOT NULL,
                repo_id TEXT NOT NULL,
                preference_key TEXT NOT NULL,
                preference_value TEXT NOT NULL,
                source TEXT NOT NULL,
                version INTEGER NOT NULL DEFAULT 1,
                PRIMARY KEY (user_id, repo_id, preference_key)
            ) 
        """
        )

def save_preference(
    user_id, repo_id, preference_key, preference_value, source
):
    with sqlite3.connect(DB) as conn:
        conn.execute(
            """
            INSERT INTO prefrences (
                user_id, repo_id, preference_key,
                preference_value, source
            )
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(user_id, repo_id, preference_key)
            DO UPDATE SET
                preference_value = excluded.preference_value,
                source = excluded.source,
                version = prefrences.version + 1
            """,
            (user_id, repo_id, preference_key, preference_value, source),
        )

def get_preference(user_id, repo_id, preference_key):

    with sqlite3.connect(DB) as conn:
        cursor = conn.execute(
            """
            SELECT preference_value, source, version FROM prefrences
            WHERE user_id = ? AND repo_id = ? AND preference_key = ?
            """,
            (user_id, repo_id, preference_key),
        )
        rows = cursor.fetchall()
        if rows:
            return rows[0]  # Return the first matching preference

        else:
            return None
        

if __name__ == "__main__":
    initialize_dv()
    save_preference(user_id = 'asha', repo_id = "shop", preference_key = "review_format", preference_value = "bullet_points", source = "explicit_user_save")
    save_preference(user_id = 'asha', repo_id = "billings", preference_key = "review_format", preference_value = "detailed", source = "user")
    save_preference(user_id = 'ravi', repo_id = "shop", preference_key = "review_format", preference_value = "short", source = "user")
    # save_preference(user_id = 'asha', repo_id = "shop", preference_key = "review_format", preference_value = "CHECK LIST", source = "explicit_user_save")

    # preference = get_preference("asha", "billings", "review_format")
    preference = get_preference("asha", "shop", "review_format")

    print(preference)