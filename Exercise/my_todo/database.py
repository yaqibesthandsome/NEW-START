from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import declarative_base

# 1. 连接SQLite（文件数据库），开启回显方便看SQL语句
SQLALCHEMY_DATABASE_URL = "sqlite+aiosqlite:///./todo.db"
engine = create_async_engine(SQLALCHEMY_DATABASE_URL, echo=True)

# 2. 创建异步会话工厂
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

# 3. 基类，用于定义数据表模型
Base = declarative_base()

# 4. 依赖注入函数，用于FastAPI获取数据库会话
async def get_db():
    async with AsyncSessionLocal() as session:
        yield session


from sqlalchemy import Column, Integer, String, Boolean

class TodoDB(Base):
    __tablename__ = "todos"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    description = Column(String, nullable=True)
    completed = Column(Boolean, default=False)