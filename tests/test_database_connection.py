
from apps.commerce_api.database.connection import (
    check_db_connection
)


def test_mysql_connection():
    assert check_db_connection() is True


if __name__ == "__main__":
    test_mysql_connection()
    print("Database test passed!")
