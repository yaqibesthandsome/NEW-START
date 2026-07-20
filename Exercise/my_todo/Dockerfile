# 1. 指定基础镜像（轻量级 Python 环境）[reference:14]
FROM python:3.11-slim

# 2. 设置工作目录[reference:15]
WORKDIR /app

# 3. 复制依赖文件并安装（先复制这个是为了利用缓存，加速构建）[reference:16]
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 4. 复制项目所有文件到镜像中[reference:17]
COPY . .

# 5. 声明容器运行时监听的端口[reference:18]
EXPOSE 8000

# 6. 启动命令[reference:19]
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]