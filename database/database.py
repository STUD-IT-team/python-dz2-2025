#data.db file removed to prevent db leak.
import sqlite3
import aiosqlite
from typing import Optional
from core.resources import ELDER_STUDENT_ID


class DBStudents:
    DB_PATH = "database/data.db"


    @classmethod
    async def init_db(cls):
        async with aiosqlite.connect(cls.DB_PATH) as db:
            await db.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY,
                first_name TEXT,
                last_name TEXT,
                username TEXT,
                birthdate TEXT,
                ordinal_number INTEGER,
                eng_subgroup TEXT
            )
            """)
            cursor = await db.execute("SELECT COUNT(*) FROM students")
            count = await cursor.fetchone()
            if count[0] == 0:
                student_list = [(1111111111, "Иван", "Иванов", "@ivanivanov", "01.01", 1, "strong")] #real data removed to prevent leak, here is the example
                await db.executemany("INSERT INTO students (id, first_name, last_name, username, birthdate, ordinal_number, eng_subgroup) VALUES (?, ?, ?, ?, ?, ?, ?)", student_list)
                await db.commit()


    @classmethod
    async def getFirstnameByID(cls, user_id: int) -> Optional[str]:
        async with aiosqlite.connect(cls.DB_PATH) as db:
            cursor = await db.execute("SELECT first_name FROM students WHERE id = ?", (user_id,))
            result = await cursor.fetchone()
            if result is None or result[0] is None:
                return None
            return result[0]


    @classmethod
    async def getLastnameByID(cls, user_id: int) -> Optional[str]:
        async with aiosqlite.connect(cls.DB_PATH) as db:
            cursor = await db.execute("SELECT last_name FROM students WHERE id = ?", (user_id,))
            result = await cursor.fetchone()
            if result is None or result[0] is None:
                return None
            return result[0]


    @classmethod
    async def getUsernameByID(cls, user_id: int) -> Optional[str]:
        async with aiosqlite.connect(cls.DB_PATH) as db:
            cursor = await db.execute("SELECT username FROM students WHERE id = ?", (user_id,))
            result = await cursor.fetchone()
            if result is None or result[0] is None:
                return None
            return result[0]


    @classmethod
    async def getAllUsernames(cls) -> str:
        async with aiosqlite.connect(cls.DB_PATH) as db:
            cursor = await db.execute("SELECT username FROM students WHERE username IS NOT NULL")
            result = await cursor.fetchall()
            return " ".join(res[0] for res in result)


    @classmethod
    async def getUsernamesInRange(cls, start_num: int = 1, end_num: int = 18) -> str:
        async with aiosqlite.connect(cls.DB_PATH) as db:
            cursor = await db.execute("SELECT username FROM students WHERE ordinal_number BETWEEN ? AND ? AND username IS NOT NULL", (start_num, end_num))
            result = await cursor.fetchall()
            return " ".join(res[0] for res in result)


    @classmethod
    async def compareBirthdate(cls, current_date: str) -> Optional[list[int]]:
        async with aiosqlite.connect(cls.DB_PATH) as db:
            cursor = await db.execute("SELECT id FROM students WHERE birthdate = ?", (current_date,))
            result = await cursor.fetchall()
            if result is None:
                return None
            result = [res[0] for res in result]
            return result


    @classmethod
    async def setUsernameByID(cls, user_id: int, user_username: str) -> bool:
        async with aiosqlite.connect(cls.DB_PATH) as db:
            cursor = await db.execute("UPDATE students SET username = ? WHERE id = ?", (user_username, user_id))
            await db.commit()
            if cursor.rowcount == 0:
                return False
            return True


    @classmethod
    async def listAllStudentsByFirstnameLastnameAndUsername(cls) -> Optional[list[str]]:
        async with aiosqlite.connect(cls.DB_PATH) as db:
            cursor = await db.execute("SELECT first_name, last_name, username FROM students WHERE first_name IS NOT NULL AND last_name IS NOT NULL AND id != ?", (ELDER_STUDENT_ID,))
            result = await cursor.fetchall()
            if result is None:
                return None
            full_names = [f"{first_name} {last_name} ({username})" for first_name, last_name, username in result]
            return full_names


    @classmethod
    async def listElderStudentByFirstnameLastnameAndUsername(cls) -> Optional[str]:
        async with aiosqlite.connect(cls.DB_PATH) as db:
            cursor = await db.execute("SELECT first_name, last_name, username FROM students WHERE id = ?", (ELDER_STUDENT_ID,))
            result = await cursor.fetchone()
            if result is None or result[0] is None or result[1] is None or result[2] is None:
                return None
            first_name, last_name, username = result
            full_name = f"{first_name} {last_name} ({username})"
            return full_name


    @classmethod
    async def getWeakSubgroupUsernames(cls) -> Optional[str]:
        async with aiosqlite.connect(cls.DB_PATH) as db:
            cursor = await db.execute("SELECT username FROM students WHERE eng_subgroup = ?", ("weak",))
            result = await cursor.fetchall()
            if result is None:
                return None
            result = " ".join(res[0] for res in result)
            return result

    
    @classmethod
    async def getStrongSubgroupUsernames(cls) -> Optional[str]:
        async with aiosqlite.connect(cls.DB_PATH) as db:
            cursor = await db.execute("SELECT username FROM students WHERE eng_subgroup = ?", ("strong",))
            result = await cursor.fetchall()
            if result is None:
                return None
            result = " ".join(res[0] for res in result)
            return result
