
from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional, List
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

# 3. 内存存储（模拟数据库）
fake_db = []
current_id = 1


# 获取单个任务 (HTTP 200 OK, 找不到返回 404)
@app.get("/tasks", response_model=List[Task])
async def get_all_tasks(skip: int = 0, limit: int = 10):
    return fake_db[skip : skip + limit]
    # 主动抛出404（这就是你学的HTTP状态码）
    from fastapi import HTTPException
    raise HTTPException(status_code=404, detail="任务未找到")
# 创建任务 (HTTP 201 Created)
@app.post("/tasks", response_model=Task, status_code=201)
async def create_task(task_in: TaskCreate):
    global current_id
    # 将Pydantic模型转为字典，并添加id和默认completed
    new_task = task_in.dict()
    new_task.update({"id": current_id, "completed": False})
    fake_db.append(new_task)
    current_id += 1
    return new_task

# 修改任务 (HTTP 200 OK)
@app.put("/tasks/{task_id}", response_model=Task)
async def update_task(task_id: int, task_in: TaskUpdate):
    for task in fake_db:
        if task["id"] == task_id:
            # 只更新传过来的字段（dict排除未传的None）
            update_data = task_in.dict(exclude_unset=True)
            task.update(update_data)
            return task
    raise HTTPException(status_code=404, detail="任务未找到")

# 删除任务 (HTTP 204 No Content, 无返回体)
@app.delete("/tasks/{task_id}", status_code=204)
async def delete_task(task_id: int):
    for idx, task in enumerate(fake_db):
        if task["id"] == task_id:
            fake_db.pop(idx)
            return  # 返回空，配合204状态码
    raise HTTPException(status_code=404, detail="任务未找到")