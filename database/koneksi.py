"""Koneksi MySQL (Laragon: user root, tanpa password). Bisa diubah lewat environment variable."""
import os

import mysql.connector


class Koneksi:
    CONFIG = dict(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASS", ""),
        database=os.getenv("DB_NAME", "peminjaman_ft"),
    )

    @classmethod
    def jalankan(cls, sql, params=(), ambil=False):
        """ambil=True -> list[dict]; selain itu commit dan kembalikan lastrowid."""
        con = mysql.connector.connect(**cls.CONFIG)
        try:
            cur = con.cursor(dictionary=True)
            cur.execute(sql, params)
            if ambil:
                return cur.fetchall()
            con.commit()
            return cur.lastrowid
        finally:
            con.close()
