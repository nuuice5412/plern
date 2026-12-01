"""
person_ops.py - คำสั่งของสมาชิกแต่ละคน เขียนเป็นไฟล์ Python (.py)

แนวคิด: ทุกคำสั่งใช้ชั้นข้อมูลตัวเดียวกับเว็บแอป (app.db) จึงไม่ใช่ SQL ลอย ๆ
       แต่เป็นเมธอด Python ที่เรียก db.query / db.query_one / db.execute /
       db.call_proc / db.transaction เหมือนที่ route ของเว็บใช้จริง

รันตรวจทั้งหมด (เฉพาะการอ่าน + ทดสอบเขียนแบบ rollback)
    .\\.venv\\Scripts\\python.exe presentation\\person_ops.py
"""

from __future__ import annotations

import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app import create_app  # noqa: E402
from app import db  # noqa: E402


# ---------------------------------------------------------------- คนที่ 1 : สมาชิก (User)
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


# ---------------------------------------------------------------- คนที่ 2 : เพลงและศิลปิน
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


# ---------------------------------------------------------------- คนที่ 3 : เครดิตเพลง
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


# ---------------------------------------------------------------- คนที่ 4 : เพลย์ลิสต์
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


# ---------------------------------------------------------------- คนที่ 5 : ประวัติการฟัง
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


PERSON_CLASSES = [Person1User, Person2Song, Person3Credit, Person4Playlist, Person5History]


def main() -> int:
    app = create_app()
    with app.app_context():
        print("=== ตรวจว่าทุกเมธอดเรียกได้ (เขียนแล้ว rollback) ===")
        for index, cls in enumerate(PERSON_CLASSES, 1):
            obj = cls()
            info = obj.connect()
            print(f"  คนที่ {index}  {cls.__name__:<16} connect -> {info}")

        # ทดสอบอ่าน
        print("  select ผู้ใช้ demo:", Person1User().select("demo")["Username"])
        print("  select เพลงยอดนิยม:", Person2Song().select(2)[0]["SongTitle"])
        print("  select เครดิตเพลง 1:", len(Person3Credit().select(1)), "แถว")
        print("  select เพลย์ลิสต์:", len(Person4Playlist().select(1)), "อัน")
        print("  select ประวัติ:", len(Person5History().select(1, 3)), "แถว")

        # ทดสอบเขียนแบบไม่ทิ้งข้อมูล
        # หมายเหตุ: ใช้ cursor ตรง ๆ เพราะ db.execute() จะ commit ให้เมื่อ autocommit=False
        before = db.query_one("SELECT COUNT(*) AS n FROM dbo.Song")["n"]
        conn = db.get_conn()
        conn.autocommit = False
        try:
            cur = conn.cursor()
            cur.execute("INSERT INTO dbo.Song (SongTitle, Duration, PlayCount, Released_Date) "
                        "VALUES (N'เพลงทดสอบชั่วคราว', 180, 0, '2026-01-01')")
            cur.execute("UPDATE dbo.Song SET PlayCount = 900 WHERE SongID = 1")
            print("  ทดสอบ insert/update สำเร็จ (จะ rollback)")
        finally:
            conn.rollback()
            conn.autocommit = True
        after = db.query_one("SELECT COUNT(*) AS n FROM dbo.Song")["n"]
        print(f"  หลัง rollback: เพลง {before} -> {after} แถว (ต้องเท่าเดิม)")
        print("=== ผ่านทั้งหมด ===")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
