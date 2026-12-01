# Plern — ชุดแจกเพื่อน (CS430)

## ต้องมีอะไรในเครื่อง
1. SQL Server Express 2025 (ชื่อ instance `.\SQLEXPRESS`) + ODBC Driver 18
2. Python 3.12 (https://www.python.org/downloads/)

## ตั้งค่า 5 ขั้น

```powershell
cd <โฟลเดอร์ Spi>
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt

# กู้ฐานข้อมูล (784 เพลง)
.\.venv\Scripts\python.exe presentation\restore_db.py

# ตรวจว่าใช้ได้ ต้องได้ 74/74
.\.venv\Scripts\python.exe tools\smoke_test.py
```

## รันไฟล์ของตัวเอง

| คนที่ | ไฟล์ | หัวข้อ |
|---|---|---|
| 1 | `tools\person1_user.py` | ระบบสมาชิก (User) |
| 2 | `tools\person2_song.py` | เพลงและศิลปิน (Song, Artist) |
| 3 | `tools\person3_credit.py` | เครดิตเพลง (Role, Song_Artist_Role) |
| 4 | `tools\person4_playlist.py` | เพลย์ลิสต์ (Playlist, Playlist_Detail) |
| 5 | `tools\person5_history.py` | ประวัติการฟัง (History) |

```powershell
.\.venv\Scripts\python.exe tools\person2_song.py
```

ผลลัพธ์ที่ถูกต้อง (ตัวอย่างคนที่ 2)

```
=== คนที่ 2 : เพลงและศิลปิน (ตาราง Song, Artist) ===
  connect : {'songs': 784}
  select  : ['คิดมาก', 'หลุมอากาศ', 'ขาหมู']
  เขียนข้อมูลสำเร็จ (จะ rollback)
=== จบการทดสอบ ===
```

## เปิดเว็บ

```powershell
$env:FLASK_DEBUG='0'
.\.venv\Scripts\python.exe run.py
# http://127.0.0.1:5000  (demo / demo1234)
```

## ถ้าติดปัญหา

| อาการ | แก้ |
|---|---|
| `Cannot open database` | ยังไม่ได้กู้ `.bak` → รัน `presentation\restore_db.py` |
| `Login failed` | SQL Server ไม่ได้รัน → services.msc → SQL Server (SQLEXPRESS) |
| `connect : {'songs': ...}` ไม่ใช่ 784 | ฐานข้อมูลไม่ถูกกู้ หรือ `.env.local` ชี้ผิด instance |
| เปิดเว็บแล้วค้าง | มี `BEGIN TRANSACTION` ค้างใน SSMS → รัน `ROLLBACK;` |
| ต้องการฐานข้อมูลกลับเป็นเดิม | `presentation\restore_db.py` |

## หมายเหตุ

- ชุด **Lite** ไม่มีไฟล์เสียงและรูปภาพ (ไฟล์ `.py` + ฐานข้อมูลยังใช้ได้ครบ) — ใช้ศึกษาโค้ด/ซ้อม SSMS
- ชุด **Full** มีไฟล์เสียง 778 MB และรูปภาพ 33 MB ครบ (ต้องมีถึงจะเล่นเพลงบนเว็บได้)
- `.env.local` ตั้งค่าไว้ให้แล้ว (`.\SQLEXPRESS`, `MusicStreamingDB`) — ถ้าเครื่องไหนชื่อ instance ต่าง ให้แก้ไฟล์นี้
