from dataclasses import dataclass
from enum import Enum
import sqlite3


class SearchStatus(str, Enum):
    OK = "ok"
    INVALID_INPUT = "invalid_input"
    FORBIDDEN = "forbidden"
    NOT_FOUND = "not_found"
    ERROR = "error"


@dataclass(frozen=True)
class ServerAuthContext:
    """信頼できるサーバー側認証・認可処理が作成するコンテキスト。"""

    authenticated: bool
    role: str
    authorized_department_id: int | None


@dataclass(frozen=True)
class Employee:
    name: str
    work_email: str


@dataclass(frozen=True)
class SearchResult:
    status: SearchStatus
    employees: tuple[Employee, ...] = ()


def search_employees(
    conn: sqlite3.Connection,
    *,
    auth: ServerAuthContext,
    name: object,
    limit: object,
) -> SearchResult:
    """認可済みの自部署に限定して氏名を部分一致検索する。"""

    if (
        not isinstance(auth, ServerAuthContext)
        or auth.authenticated is not True
        or auth.role != "employee"
        or isinstance(auth.authorized_department_id, bool)
        or not isinstance(auth.authorized_department_id, int)
        or auth.authorized_department_id <= 0
    ):
        return SearchResult(SearchStatus.FORBIDDEN)

    if (
        not isinstance(name, str)
        or not name.strip()
        or len(name.strip()) > 100
        or isinstance(limit, bool)
        or not isinstance(limit, int)
        or not 1 <= limit <= 100
    ):
        return SearchResult(SearchStatus.INVALID_INPUT)

    search_name = name.strip()

    cursor = None
    try:
        cursor = conn.execute(
            """
            SELECT full_name, work_email
            FROM employees
            WHERE department_id = ?
              AND instr(full_name, ?) > 0
            ORDER BY full_name COLLATE NOCASE, work_email COLLATE NOCASE
            LIMIT ?
            """,
            (auth.authorized_department_id, search_name, limit),
        )
        rows = cursor.fetchall()
    except sqlite3.Error:
        # SQL、検索語、個人情報、例外メッセージは返さない・記録しない。
        return SearchResult(SearchStatus.ERROR)
    finally:
        if cursor is not None:
            cursor.close()

    if not rows:
        return SearchResult(SearchStatus.NOT_FOUND)

    return SearchResult(
        SearchStatus.OK,
        tuple(Employee(name=row[0], work_email=row[1]) for row in rows),
    )
