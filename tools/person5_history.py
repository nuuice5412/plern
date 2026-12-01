"""
person5_history.py - ส่วนของ "คนที่ 5" : ประวัติการฟัง (ตาราง History)

ตรวจการเชื่อมต่อ · ดูประวัติ · บันทึกการฟัง (trigger บวกยอด) · แก้เวลา · ลบรายการ

วิธีรัน (ในโฟลเดอร์โปรเจกต์)

    .\.venv\Scripts\python.exe tools\person5_history.py

คำสั่งจะทดสอบกับฐานข้อมูลจริง แล้ว rollback ตอนจบ (ข้อมูลไม่เปลี่ยน)
"""

from __future__ import annotations

import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app import create_app  # noqa: E402
from app import db  # noqa: E402


class Person5History:
    """ตาราง History — รับผิดชอบการบันทึกการฟัง และทริกเกอร์ที่บวกยอด PlayCount"""

    def connect(self) -> dict:
        # นับประวัติการฟังทั้งหมด
        return db.query_one("SELECT COUNT(*) AS plays FROM dbo.History")

    def select(self, user_id: int, limit: int = 5) -> list[dict]:
        # ประวัติการฟังล่าสุดของผู้ใช้คนหนึ่ง
        return db.query("""
            SELECT TOP (?) h.HistoryID, s.SongTitle, h.Played_At
            FROM dbo.History h
            JOIN dbo.Song s ON s.SongID = h.SongID
            WHERE h.UserID = ?
            ORDER BY h.Played_At DESC""", (limit, user_id))

    def insert(self, user_id: int, song_id: int) -> int:
        # บันทึกการฟัง 1 ครั้ง -> trigger บวก PlayCount ให้อัตโนมัติ
        rows = db.call_proc("""
            EXEC dbo.usp_History_Record @UserID = ?, @SongID = ?;
            SELECT PlayCount FROM dbo.Song WHERE SongID = ?;""",
            (user_id, song_id, song_id))
        return rows[0]["PlayCount"]

    def update(self, history_id: int) -> int:
        # แก้เวลาของรายการ (ไม่กระทบยอด PlayCount เพราะ trigger ผูกกับ INSERT)
        return db.execute("""
            UPDATE dbo.History SET Played_At = DATEADD(DAY, -1, Played_At)
            WHERE HistoryID = ?""", (history_id,))

    def delete(self, history_id: int) -> int:
        # ลบรายการประวัติ (ยอด PlayCount ไม่ลด เพราะเป็นค่าสะสม)
        return db.execute("DELETE FROM dbo.History WHERE HistoryID = ?", (history_id,))


def main() -> int:
    app = create_app()
    with app.app_context():
        obj = Person5History()
        print("=== คนที่ 5 : ประวัติการฟัง (ตาราง History) ===")
        print("  connect :", obj.connect())

        # ---- ทดสอบคำสั่งอ่าน (ไม่เปลี่ยนข้อมูล) ----
        print("  select  :", len(obj.select(1, 3)), "แถว")

        # ---- ทดสอบคำสั่งเขียน แล้ว rollback ----
        conn = db.get_conn()
        conn.autocommit = False
        try:
            cur = conn.cursor()
            cur.execute("INSERT INTO dbo.History (UserID, SongID, Played_At) "
                        "VALUES (1, 3, SYSDATETIME())")
            print("  เขียนข้อมูลสำเร็จ (จะ rollback)")
        finally:
            conn.rollback()
            conn.autocommit = True
        print("=== จบการทดสอบ ===")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
