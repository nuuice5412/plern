"""
person3_credit.py - ส่วนของ "คนที่ 3" : เครดิตเพลง (ตาราง Role, Song_Artist_Role)

ตรวจการเชื่อมต่อ · ดูเครดิต · เพิ่มศิลปินเข้าบทบาท · เปลี่ยนบทบาท · ลบความสัมพันธ์

วิธีรัน (ในโฟลเดอร์โปรเจกต์)

    .\.venv\Scripts\python.exe tools\person3_credit.py

คำสั่งจะทดสอบกับฐานข้อมูลจริง แล้ว rollback ตอนจบ (ข้อมูลไม่เปลี่ยน)
"""

from __future__ import annotations

import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app import create_app  # noqa: E402
from app import db  # noqa: E402


class Person3Credit:
    """ตาราง Role และ Song_Artist_Role — รับผิดชอบความสัมพันธ์ M:N ของเพลงกับศิลปิน"""

    def connect(self) -> dict:
        # นับความสัมพันธ์ทั้งหมดในตารางกลาง
        return db.query_one("SELECT COUNT(*) AS rows_ FROM dbo.Song_Artist_Role")

    def select(self, song_id: int) -> list[dict]:
        # เครดิตของเพลงหนึ่ง (JOIN 3 ตาราง)
        return db.query("""
            SELECT s.SongTitle, a.ArtistName, r.[Role]
            FROM dbo.Song_Artist_Role sar
            JOIN dbo.Song   s ON s.SongID   = sar.SongID
            JOIN dbo.Artist a ON a.ArtistID = sar.ArtistID
            JOIN dbo.[Role] r ON r.RoleID   = sar.RoleID
            WHERE sar.SongID = ?""", (song_id,))

    def insert(self, song_id: int, artist_id: int, role_id: int) -> int:
        # เพิ่มศิลปินเข้าบทบาทในเพลง (เพิ่ม 1 แถว ไม่ต้องแก้ตาราง Song)
        return db.execute("""
            INSERT INTO dbo.Song_Artist_Role (SongID, ArtistID, RoleID)
            VALUES (?, ?, ?)""", (song_id, artist_id, role_id))

    def update(self, song_id: int, artist_id: int, role_id: int) -> int:
        # เปลี่ยนบทบาทของศิลปินในเพลงนั้น
        return db.execute("""
            UPDATE dbo.Song_Artist_Role SET RoleID = ?
            WHERE SongID = ? AND ArtistID = ?""", (role_id, song_id, artist_id))

    def delete(self, song_id: int, artist_id: int) -> int:
        # ลบความสัมพันธ์ (ข้อมูลเพลงและศิลปินยังอยู่ครบ)
        return db.execute("""
            DELETE FROM dbo.Song_Artist_Role
            WHERE SongID = ? AND ArtistID = ?""", (song_id, artist_id))


def main() -> int:
    app = create_app()
    with app.app_context():
        obj = Person3Credit()
        print("=== คนที่ 3 : เครดิตเพลง (ตาราง Role, Song_Artist_Role) ===")
        print("  connect :", obj.connect())

        # ---- ทดสอบคำสั่งอ่าน (ไม่เปลี่ยนข้อมูล) ----
        print("  select  :", len(obj.select(1)), "แถว")

        # ---- ทดสอบคำสั่งเขียน แล้ว rollback ----
        conn = db.get_conn()
        conn.autocommit = False
        try:
            cur = conn.cursor()
            cur.execute("INSERT INTO dbo.Song_Artist_Role (SongID, ArtistID, RoleID) "
                        "SELECT 1, 3, 2 WHERE NOT EXISTS (SELECT 1 FROM dbo.Song_Artist_Role "
                        "WHERE SongID = 1 AND ArtistID = 3)")
            print("  เขียนข้อมูลสำเร็จ (จะ rollback)")
        finally:
            conn.rollback()
            conn.autocommit = True
        print("=== จบการทดสอบ ===")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
