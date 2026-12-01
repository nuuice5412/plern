"""
person2_song.py - ส่วนของ "คนที่ 2" : เพลงและศิลปิน (ตาราง Song, Artist)

ตรวจการเชื่อมต่อ · เพลงยอดนิยม · เพิ่มเพลง · แก้ชื่อ/ยอดฟัง · ลบเพลง

วิธีรัน (ในโฟลเดอร์โปรเจกต์)

    .\.venv\Scripts\python.exe tools\person2_song.py

คำสั่งจะทดสอบกับฐานข้อมูลจริง แล้ว rollback ตอนจบ (ข้อมูลไม่เปลี่ยน)
"""

from __future__ import annotations

import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app import create_app  # noqa: E402
from app import db  # noqa: E402


class Person2Song:
    """ตาราง Song และ Artist — รับผิดชอบข้อมูลเพลงและศิลปินที่ทุกหน้าเว็บใช้"""

    def connect(self) -> dict:
        # ตรวจการเชื่อมต่อและนับจำนวนเพลงในฐานข้อมูล
        return db.query_one("SELECT COUNT(*) AS songs FROM dbo.Song")

    def select(self, limit: int = 5) -> list[dict]:
        # เพลงยอดนิยม (ใช้ index IX_Song_PlayCount)
        return db.query("""
            SELECT TOP (?) SongID, SongTitle, PlayCount
            FROM dbo.Song
            ORDER BY PlayCount DESC""", (limit,))

    def insert(self, title: str, duration: int, released: str) -> int:
        # เพิ่มเพลงใหม่ (ฐานข้อมูลตรวจ Duration 1-7200 ให้เองด้วย CHECK)
        return db.execute("""
            INSERT INTO dbo.Song (SongTitle, Duration, PlayCount, Released_Date)
            VALUES (?, ?, 0, ?)""", (title, duration, released))

    def update(self, song_id: int, title: str, play_count: int) -> int:
        # แก้ชื่อเพลงและยอดฟัง (หน้าเว็บจะเปลี่ยนทันทีเมื่อรีเฟรช)
        return db.execute("""
            UPDATE dbo.Song SET SongTitle = ?, PlayCount = ?
            WHERE SongID = ?""", (title, play_count, song_id))

    def delete(self, song_id: int) -> int:
        # ลบเพลงได้เฉพาะเมื่อไม่มีประวัติหรือเพลย์ลิสต์อ้างอิงอยู่
        return db.execute("DELETE FROM dbo.Song WHERE SongID = ?", (song_id,))


def main() -> int:
    app = create_app()
    with app.app_context():
        obj = Person2Song()
        print("=== คนที่ 2 : เพลงและศิลปิน (ตาราง Song, Artist) ===")
        print("  connect :", obj.connect())

        # ---- ทดสอบคำสั่งอ่าน (ไม่เปลี่ยนข้อมูล) ----
        print("  select  :", [s["SongTitle"] for s in obj.select(3)])

        # ---- ทดสอบคำสั่งเขียน แล้ว rollback ----
        conn = db.get_conn()
        conn.autocommit = False
        try:
            cur = conn.cursor()
            cur.execute("INSERT INTO dbo.Song (SongTitle, Duration, PlayCount, Released_Date) "
                        "VALUES (N'เพลงทดสอบชั่วคราว', 180, 0, '2026-01-01')")
            print("  เขียนข้อมูลสำเร็จ (จะ rollback)")
        finally:
            conn.rollback()
            conn.autocommit = True
        print("=== จบการทดสอบ ===")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
