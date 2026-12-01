"""
person1_user.py - ส่วนของ "คนที่ 1" : ระบบสมาชิก (ตาราง User)

ตรวจการเชื่อมต่อ · ดึงผู้ใช้ · สมัครสมาชิก · แก้ข้อมูลบัญชี · ลบผู้ใช้

วิธีรัน (ในโฟลเดอร์โปรเจกต์)

    .\.venv\Scripts\python.exe tools\person1_user.py

คำสั่งจะทดสอบกับฐานข้อมูลจริง แล้ว rollback ตอนจบ (ข้อมูลไม่เปลี่ยน)
"""

from __future__ import annotations

import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app import create_app  # noqa: E402
from app import db  # noqa: E402


class Person1User:
    """ตาราง User — รับผิดชอบการสมัครสมาชิก แก้ไขบัญชี และเปลี่ยนรหัสผ่าน"""

    def connect(self) -> dict:
        # ตรวจว่าเชื่อมต่อฐานข้อมูลได้ และดูว่ากำลังใช้ฐานข้อมูลอะไร
        return db.query_one(
            "SELECT DB_NAME() AS database_name, SUSER_SNAME() AS login_name")

    def select(self, username: str) -> dict | None:
        # ดึงผู้ใช้ตามชื่อผู้ใช้ (ใช้ตอนล็อกอิน)
        return db.query_one("""
            SELECT UserID, Username, Password, Email, Country
            FROM dbo.[User]
            WHERE Username = ?""", (username,))

    def insert(self, username: str, password_hash: str, email: str) -> int:
        # สมัครสมาชิกผ่าน stored procedure แล้วรับ UserID ใหม่กลับมา
        rows = db.call_proc("""
            DECLARE @new_id INT;
            EXEC dbo.usp_User_Register
                 @Username = ?, @Password = ?, @Email = ?,
                 @NewUserID = @new_id OUTPUT;
            SELECT @new_id AS NewUserID;""",
            (username, password_hash, email))
        return rows[0]["NewUserID"]

    def update(self, user_id: int, email: str, country: str) -> int:
        # แก้ไขข้อมูลบัญชีของผู้ใช้ (ผูกเงื่อนไขกับ UserID เจ้าของเท่านั้น)
        return db.execute("""
            UPDATE dbo.[User] SET Email = ?, Country = ?
            WHERE UserID = ?""", (email, country, user_id))

    def delete(self, user_id: int) -> None:
        # ลบผู้ใช้ต้องลบตารางลูกก่อน เพราะ Foreign Key เป็น NO ACTION
        with db.transaction() as cur:
            cur.execute("DELETE FROM dbo.History WHERE UserID = ?", (user_id,))
            cur.execute("""DELETE FROM dbo.Playlist_Detail WHERE PlaylistID IN
                           (SELECT PlaylistID FROM dbo.Playlist WHERE UserID = ?)""", (user_id,))
            cur.execute("DELETE FROM dbo.Playlist WHERE UserID = ?", (user_id,))
            cur.execute("DELETE FROM dbo.[User] WHERE UserID = ?", (user_id,))


def main() -> int:
    app = create_app()
    with app.app_context():
        obj = Person1User()
        print("=== คนที่ 1 : ระบบสมาชิก (ตาราง User) ===")
        print("  connect :", obj.connect())

        # ---- ทดสอบคำสั่งอ่าน (ไม่เปลี่ยนข้อมูล) ----
        print("  select  :", obj.select("demo")["Username"])

        # ---- ทดสอบคำสั่งเขียน แล้ว rollback ----
        conn = db.get_conn()
        conn.autocommit = False
        try:
            cur = conn.cursor()
            cur.execute("UPDATE dbo.[User] SET Country = N'TH' WHERE UserID = 1")
            print("  เขียนข้อมูลสำเร็จ (จะ rollback)")
        finally:
            conn.rollback()
            conn.autocommit = True
        print("=== จบการทดสอบ ===")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
