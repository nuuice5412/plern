"""
person4_playlist.py - ส่วนของ "คนที่ 4" : เพลย์ลิสต์ (ตาราง Playlist, Playlist_Detail)

ตรวจการเชื่อมต่อ · ดูเพลย์ลิสต์ · สร้างเพลย์ลิสต์ · แก้ชื่อ · ลบเพลย์ลิสต์

วิธีรัน (ในโฟลเดอร์โปรเจกต์)

    .\.venv\Scripts\python.exe tools\person4_playlist.py

คำสั่งจะทดสอบกับฐานข้อมูลจริง แล้ว rollback ตอนจบ (ข้อมูลไม่เปลี่ยน)
"""

from __future__ import annotations

import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app import create_app  # noqa: E402
from app import db  # noqa: E402


class Person4Playlist:
    """ตาราง Playlist และ Playlist_Detail — รับผิดชอบการสร้างและจัดการเพลย์ลิสต์"""

    def connect(self) -> dict:
        # นับเพลย์ลิสต์ทั้งหมดในฐานข้อมูล
        return db.query_one("SELECT COUNT(*) AS playlists FROM dbo.Playlist")

    def select(self, user_id: int) -> list[dict]:
        # เพลย์ลิสต์ของผู้ใช้ พร้อมจำนวนเพลงในแต่ละอัน
        return db.query("""
            SELECT p.PlaylistID, p.PLname, COUNT(d.SongID) AS songs
            FROM dbo.Playlist p
            LEFT JOIN dbo.Playlist_Detail d ON d.PlaylistID = p.PlaylistID
            WHERE p.UserID = ?
            GROUP BY p.PlaylistID, p.PLname
            ORDER BY p.PlaylistID""", (user_id,))

    def insert(self, user_id: int, name: str) -> int:
        # สร้างเพลย์ลิสต์ผ่าน stored procedure (ได้ PlaylistID ใหม่กลับมา)
        rows = db.call_proc("""
            DECLARE @new_id INT;
            EXEC dbo.usp_Playlist_Create
                 @UserID = ?, @PLname = ?, @NewPlaylistID = @new_id OUTPUT;
            SELECT @new_id AS NewPlaylistID;""", (user_id, name))
        return rows[0]["NewPlaylistID"]

    def update(self, playlist_id: int, name: str) -> int:
        # แก้ชื่อเพลย์ลิสต์ของตัวเอง
        return db.execute("UPDATE dbo.Playlist SET PLname = ? WHERE PlaylistID = ?",
                          (name, playlist_id))

    def delete(self, playlist_id: int) -> None:
        # ลบเพลย์ลิสต์: ลบตารางลูกก่อนลบตารางแม่ ใน transaction เดียว
        with db.transaction() as cur:
            cur.execute("DELETE FROM dbo.Playlist_Detail WHERE PlaylistID = ?", (playlist_id,))
            cur.execute("DELETE FROM dbo.Playlist WHERE PlaylistID = ?", (playlist_id,))


def main() -> int:
    app = create_app()
    with app.app_context():
        obj = Person4Playlist()
        print("=== คนที่ 4 : เพลย์ลิสต์ (ตาราง Playlist, Playlist_Detail) ===")
        print("  connect :", obj.connect())

        # ---- ทดสอบคำสั่งอ่าน (ไม่เปลี่ยนข้อมูล) ----
        print("  select  :", [p["PLname"] for p in obj.select(1)])

        # ---- ทดสอบคำสั่งเขียน แล้ว rollback ----
        conn = db.get_conn()
        conn.autocommit = False
        try:
            cur = conn.cursor()
            cur.execute("INSERT INTO dbo.Playlist (PLname, UserID, Create_Date) "
                        "VALUES (N'เพลย์ลิสต์ซ้อม', 1, SYSDATETIME())")
            print("  เขียนข้อมูลสำเร็จ (จะ rollback)")
        finally:
            conn.rollback()
            conn.autocommit = True
        print("=== จบการทดสอบ ===")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
