# Context for Gemini AI (Updated 2026-01-04)

## 🤖 Robot Identity
- **Model**: Picar-X (Raspberry Pi 3 base).
- **Primary Task**: Multi-sensor Edge-to-Cloud robotics data pipeline.
- **Storage Target**: `edge-to-cloud-robotics-landing-s3` [cite: 2025-12-26].

## 🔧 Hardware Specs & Connectivity
- **Ultrasonic Sensor**: 16-bit distance value in Registers 16 (High) and 17 (Low) at I2C `0x14`.
- **IMU Sensor (BNO085)**: 
    - **Physical Connection**: Bypassed Robot Hat; directly wired to Pi 3 GPIO (I2C-1 pins).
    - **Logic**: Uses `adafruit-circuitpython-bno08x` library.
- **I2C Sharing**: Both sensors share `/dev/i2c-1` via separate Docker containers.

## ☁️ Cloud & Storage Configuration
- **S3 Bucket**: `edge-to-cloud-robotics-landing-s3` [cite: 2025-12-26].
- **MinIO Endpoint**: `http://192.168.0.190:9000` (API) / `:9001` (Console).
- **Region**: `eu-west-1` (Default for MinIO setup).
- **Environment Variables**:
    - `S3_ENDPOINT`: Endpoint URL for boto3 client.
    - `AWS_ACCESS_KEY_ID`: Stored in `.env` (Required for authentication).
    - `AWS_SECRET_ACCESS_KEY`: Stored in `.env` (Required for authentication).
- **Data Retention**: Local files moved to `/app/bags/uploaded` after sync and kept for 7 days.

## 🐳 Docker & Software Architecture
- **Environment**: All scripts run inside `picarx-gateway` container.
- **Host Mount**: `~/picar_lite` (Host) -> `/app` (Container).
- **Service Models (Docker Compose)**:
    - `ultrasonic`: Permanent background driver for distance data.
    - `imu`: Permanent background driver for motion data.
    - `recorder`: On-demand ROS 2 bag recording for `/robot/imu` and `/robot/ultrasonic/distance`.
    - `sync`: On-demand Python script for categorized S3 uploads.

## 📜 Coding & Data Standards
- **Language**: All code, filenames, and logs must be in English [cite: 2026-01-02].
- **S3 Hierarchy**:
    - `imu/YYYY-MM-DD/`: Raw IMU data.
    - `ultrasonic/YYYY-MM-DD/`: Raw distance data.
    - `recordings/YYYY-MM-DD/`: ROS 2 bag files (.db3).
- **Security**: AWS/MinIO credentials managed via `.env` file.

## 🔄 Current Progress (Jan 2026)
- **Status**: Pipeline fully operational from hardware to cloud.
- **Recent Change**: Refactored to multi-service architecture for independent sensor management.
- **Verification**: Confirmed local time sync and S3 Last Modified consistency (Today, 21:44).