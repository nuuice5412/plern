"""
i18n.py - tiny translation layer for the app chrome

Only the shared shell is translated (sidebar, top bar, profile menu and the
settings/help/legal pages). Song titles, artist names and other content stay
as they are, because they are real data from the database.

Add a string: put it in both dictionaries below, then call t('key') in a template.
"""

# ไฟล์นี้ = ข้อความ UI สองภาษา (ไทย/อังกฤษ) ที่ sidebar, ตั้งค่า, help
from __future__ import annotations

from flask import session

DEFAULT = "th"

STRINGS: dict[str, dict[str, str]] = {
    "th": {
        "nav.home": "หน้าแรก",
        "nav.playlists": "คลังเพลย์ลิสต์",
        "nav.history": "ประวัติการฟัง",
        "search.placeholder": "ค้นหาเพลง หรือศิลปิน…",
        "menu.settings": "ตั้งค่า",
        "menu.help": "ช่วยเหลือ",
        "menu.terms": "ข้อกำหนดและความเป็นส่วนตัว",
        "menu.logout": "ออกจากระบบ",
        "settings.eyebrow": "บัญชีของฉัน",
        "settings.title": "ตั้งค่า",
        "settings.sub": "ข้อมูลบัญชี การใช้งาน และการตั้งค่าทั่วไป",
        "settings.tab.general": "ทั่วไป",
        "settings.tab.account": "บัญชี",
        "settings.tab.about": "เกี่ยวกับ",
        "settings.playback": "การเล่นเพลง",
        "settings.playback_note": "ระดับเสียงถูกจำไว้ในเบราว์เซอร์ของคุณ (localStorage) จึงคงอยู่แม้รีเฟรชหน้า",
        "settings.session": "เซสชัน",
        "settings.about": "เกี่ยวกับแอป",
        "settings.app": "แอป",
        "settings.stack": "เทคโนโลยี",
        "settings.version": "เวอร์ชัน",
        "settings.about_note": "โปรเจกต์วิชา Database — ข้อมูลเพลงและภาพใช้เพื่อการสาธิตเท่านั้น",
        "settings.manage": "จัดการ",
        "field.day": "วัน",
        "field.month": "เดือน",
        "field.year": "ปี ค.ศ.",
        "password.title": "รหัสผ่าน",
        "password.current": "รหัสผ่านปัจจุบัน",
        "password.new": "รหัสผ่านใหม่",
        "password.confirm": "ยืนยันรหัสผ่านใหม่",
        "password.submit": "เปลี่ยนรหัสผ่าน",
        "password.hint": "อย่างน้อย 8 ตัวอักษร",

        "edit.title": "แก้ไขข้อมูลบัญชี",
        "edit.back": "← กลับ",
        "edit.save": "บันทึกการแก้ไข",
        "edit.cancel": "ยกเลิก",
        "edit.optional": "(ไม่บังคับ)",
        "edit.password_hint": "ปล่อยว่างถ้าไม่ต้องการเปลี่ยน",
        "field.new_password": "รหัสผ่านใหม่",
        "settings.account": "ข้อมูลส่วนตัว",
        "settings.usage": "การใช้งาน",
        "settings.actions": "บัญชี",
        "settings.preferences": "การตั้งค่า",
        "settings.language": "ภาษา",
        "settings.language_hint": "เปลี่ยนภาษาของเมนูและหน้าตั้งค่า",
        "settings.save": "บันทึก",
        "settings.saved": "บันทึกการตั้งค่าแล้ว",
        "settings.playlists": "เพลย์ลิสต์",
        "settings.tracks": "เพลงในเพลย์ลิสต์",
        "settings.plays": "ครั้งที่ฟัง",
        "settings.time": "เวลาฟังรวม",
        "settings.view_history": "ดูประวัติการฟัง",
        "settings.go_playlists": "ไปที่คลังเพลย์ลิสต์",
        "field.username": "ชื่อผู้ใช้",
        "field.email": "อีเมล",
        "field.gender": "เพศ",
        "field.dob": "วันเกิด",
        "field.country": "ประเทศ",
        "field.tel": "เบอร์โทร",
        "help.eyebrow": "ช่วยเหลือ",
        "help.title": "คู่มือการใช้งาน",
        "help.sub": "คีย์ลัดและวิธีใช้เครื่องเล่นเพลง",
        "help.keys": "คีย์ลัด",
        "help.faq": "คำถามที่พบบ่อย",
        "terms.eyebrow": "ข้อกำหนด",
        "terms.title": "ข้อกำหนดและความเป็นส่วนตัว",
        "terms.sub": "โปรเจกต์วิชา Database — ใช้เพื่อการสาธิตเท่านั้น",
    },
    "en": {
        "nav.home": "Home",
        "nav.playlists": "Collection",
        "nav.history": "History",
        "search.placeholder": "Search songs or artists…",
        "menu.settings": "Settings",
        "menu.help": "Help",
        "menu.terms": "Terms & privacy",
        "menu.logout": "Log out",
        "settings.eyebrow": "My account",
        "settings.title": "Settings",
        "settings.sub": "Account details, usage and general preferences",
        "settings.tab.general": "General",
        "settings.tab.account": "Account",
        "settings.tab.about": "About",
        "settings.playback": "Playback",
        "settings.playback_note": "Volume is remembered in your browser (localStorage), so it survives a refresh.",
        "settings.session": "Session",
        "settings.about": "About",
        "settings.app": "App",
        "settings.stack": "Stack",
        "settings.version": "Version",
        "settings.about_note": "Database course project - music and artwork are for demo use only",
        "settings.manage": "Manage",
        "field.day": "Day",
        "field.month": "Month",
        "field.year": "Year",
        "password.title": "Password",
        "password.current": "Current password",
        "password.new": "New password",
        "password.confirm": "Confirm new password",
        "password.submit": "Change password",
        "password.hint": "At least 8 characters",

        "edit.title": "Edit account",
        "edit.back": "← Back",
        "edit.save": "Save changes",
        "edit.cancel": "Cancel",
        "edit.optional": "(optional)",
        "edit.password_hint": "Leave empty to keep the current password",
        "field.new_password": "New password",
        "settings.account": "Profile",
        "settings.usage": "Usage",
        "settings.actions": "Account",
        "settings.preferences": "Preferences",
        "settings.language": "Language",
        "settings.language_hint": "Changes the language of the menu and settings pages",
        "settings.save": "Save",
        "settings.saved": "Preferences saved",
        "settings.playlists": "Playlists",
        "settings.tracks": "Tracks in playlists",
        "settings.plays": "Plays",
        "settings.time": "Listening time",
        "settings.view_history": "View history",
        "settings.go_playlists": "Go to collection",
        "field.username": "Username",
        "field.email": "Email",
        "field.gender": "Gender",
        "field.dob": "Date of birth",
        "field.country": "Country",
        "field.tel": "Phone",
        "help.eyebrow": "Help",
        "help.title": "How to use",
        "help.sub": "Keyboard shortcuts and player tips",
        "help.keys": "Keyboard shortcuts",
        "help.faq": "Frequently asked",
        "terms.eyebrow": "Terms",
        "terms.title": "Terms & privacy",
        "terms.sub": "Database course project — demo use only",
    },
}

SUPPORTED = tuple(STRINGS.keys())


def current_language() -> str:
    lang = session.get("lang")
    return lang if lang in STRINGS else DEFAULT


def translate(key: str) -> str:
    lang = current_language()
    return STRINGS.get(lang, STRINGS[DEFAULT]).get(key, STRINGS[DEFAULT].get(key, key))
