from main import job
from database import init_db

if __name__ == "__main__":
    init_db()
    job()
