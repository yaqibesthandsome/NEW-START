from fastapi import Depends
from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional, List
from database import engine, AsyncSessionLocal, get_db, Base, TodoDB
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException
app = FastAPI()

# 1. 定义请求体的校验模型（刚学的Pydantic）
class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = None

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = False

# 2. 定义返回给前端的模型（包含id）
class Task(TaskCreate):
    id: int
    completed: bool = False

from contextlib import asynccontextmanager
from database import AsyncSessionLocal, get_db, Base, engine

# 这一步是建表（只在启动时执行一次）
@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield

# 修改 app 实例化，加上 lifespan
app = FastAPI(lifespan=lifespan)

# 获取所有+分页
@app.get("/tasks", response_model=List[Task])
async def get_all_tasks(skip: int = 0, limit: int = 10, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(TodoDB).offset(skip).limit(limit))
    return result.scalars().all()

# 获取单个+分页
@app.get("/tasks/{task_id}", response_model=Task)
async def get_task(task_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(TodoDB).where(TodoDB.id == task_id))
    db_todo = result.scalar_one_or_none()
    if not db_todo:
        raise HTTPException(status_code=404, detail="任务未找到")
    return db_todo

# 修改
@app.put("/tasks/{task_id}", response_model=Task)
async def update_task(task_id: int, task_in: TaskUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(TodoDB).where(TodoDB.id == task_id))
    db_todo = result.scalar_one_or_none()
    if not db_todo:
        raise HTTPException(status_code=404, detail="任务未找到")

    update_data = task_in.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_todo, key, value)

    await db.commit()
    await db.refresh(db_todo)
    return db_todo
from fastapi import Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

# 创建任务 (HTTP 201 Created)
@app.post("/tasks", response_model=Task, status_code=201)
async def create_task(task_in: TaskCreate, db: AsyncSession = Depends(get_db)):
    # 将Pydantic模型转为数据库模型
    db_todo = TodoDB(**task_in.dict())
    db.add(db_todo)
    await db.commit()          # 提交事务
    await db.refresh(db_todo)  # 刷新获取自增id
    return db_todo


# 删除任务
@app.delete("/tasks/{task_id}", status_code=204)
async def delete_task(task_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(TodoDB).where(TodoDB.id == task_id))
    db_todo = result.scalar_one_or_none()
    if not db_todo:
        raise HTTPException(status_code=404, detail="任务未找到")
    await db.delete(db_todo)
    await db.commit()
    return