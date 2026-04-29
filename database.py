"""
DB 연결 설정
SQLite 사용 (나중에 PostgreSQL로 교체 가능하도록 SQLAlchemy engine 방식)
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base, scoped_session

# DB URL — PostgreSQL로 바꾸려면 이 한 줄만 교체
# 예: "postgresql+psycopg2://user:password@localhost:5432/autopress"
DATABASE_URL = "sqlite:///autopress.db"

engine = create_engine(
    DATABASE_URL,
    echo=False,
    connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {},
)

SessionLocal = scoped_session(
    sessionmaker(autocommit=False, autoflush=False, bind=engine)
)

Base = declarative_base()


def init_db():
    """모든 테이블 생성"""
    import models  # noqa: F401  (모델 등록을 위해 import)
    Base.metadata.create_all(bind=engine)


def get_session():
    return SessionLocal()
