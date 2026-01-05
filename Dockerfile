# 使用基础版镜像，体积更小
FROM ros:humble-ros-base-jammy

# 设置环境变量，防止 apt 交互询问
ENV DEBIAN_FRONTEND=noninteractive

# 只安装 MCAP 插件和上传需要的 boto3
RUN apt-get update && apt-get install -y \
    ros-humble-rosbag2-storage-mcap \
    python3-pip \
    && rm -rf /var/lib/apt/lists/*

# 安装 S3 上传依赖 (对应你 P620 的 MinIO)
RUN pip3 install boto3 botocore

WORKDIR /app

# 保持容器运行
CMD ["bash"]
