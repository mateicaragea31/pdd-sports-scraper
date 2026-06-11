import json
import sqlite3

from itemadapter import ItemAdapter


class SQLitePipeline:
    """
    Salvează fiecare NewsArticleItem într-o bază de date SQLite.
    URL-ul articolului este cheie unică — articolele duplicate sunt ignorate.
    """

    def __init__(self, db_path: str):
        self.db_path = db_path

    @classmethod
    def from_crawler(cls, crawler):
        return cls(db_path=crawler.settings.get("SQLITE_DB_PATH", "news.db"))

    def open_spider(self, spider):
        self.conn = sqlite3.connect(self.db_path)
        self.conn.execute("PRAGMA journal_mode=WAL")
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS articles (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                url          TEXT    UNIQUE NOT NULL,
                source       TEXT,
                title        TEXT,
                summary      TEXT,
                content      TEXT,
                author       TEXT,
                published_at TEXT,
                scraped_at   TEXT,
                category     TEXT,
                tags         TEXT,   -- JSON array
                image_url    TEXT
            )
        """)
        self.conn.commit()

    def close_spider(self, spider):
        self.conn.close()

    def process_item(self, item, spider):
        adapter = ItemAdapter(item)
        tags = adapter.get("tags") or []

        try:
            self.conn.execute(
                """
                INSERT OR IGNORE INTO articles
                    (url, source, title, summary, content, author,
                     published_at, scraped_at, category, tags, image_url)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    adapter.get("url"),
                    adapter.get("source"),
                    adapter.get("title"),
                    adapter.get("summary"),
                    adapter.get("content"),
                    adapter.get("author"),
                    adapter.get("published_at"),
                    adapter.get("scraped_at"),
                    adapter.get("category"),
                    json.dumps(tags, ensure_ascii=False),
                    adapter.get("image_url"),
                ),
            )
            self.conn.commit()
        except sqlite3.Error as exc:
            spider.logger.error("SQLite error pentru %s: %s", adapter.get("url"), exc)

        return item
