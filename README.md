# Picar-X Edge-to-Cloud Data Pipeline

This project implements a professional multi-sensor robotics data acquisition system on Raspberry Pi 3. It streams data from Ultrasonic and BNO085 IMU sensors, records them using ROS 2, and synchronizes the datasets to a MinIO (S3-compatible) cloud storage.

## 🏗 System Architecture
The system is designed as a modular gateway where each sensor and task runs in its own isolated environment:
- Hardware: Raspberry Pi 3 + BNO085 IMU (Direct I2C wiring) + Ultrasonic Sensor (I2C 0x14).
- Orchestration: Docker Compose manages independent sensor services and utility tools.
- Data Pipeline: 
    - Drivers: Continuous background streaming of sensor data to ROS 2 topics.
    - Recorder: Capture time-synchronized data into .db3 bag files.
    - Sync: Automated categorization and cloud backup with local retention management.

## 🚀 Quick Start

### 1. Configuration
Ensure your .env file in the root directory contains the following credentials:
AWS_ACCESS_KEY_ID=your_access_key
AWS_SECRET_ACCESS_KEY=your_secret_key
S3_ENDPOINT=http://192.168.0.190:9000

### 2. Start Sensor Services
Launch the Ultrasonic and IMU background drivers:
docker compose up -d

### 3. Record Experiment Data
Run the recorder to capture both /robot/imu and /robot/ultrasonic/distance:
docker compose run --rm recorder
*Press Ctrl+C to stop and save the recording.*

### 4. Sync to Cloud (MinIO)
Upload the recorded bags and perform a 7-day local cleanup:
docker compose run --rm sync

## 📂 S3 Storage Hierarchy
The sync service automatically organizes data into a structured tree:
- imu/YYYY-MM-DD/ - Dedicated IMU sensor logs.
- ultrasonic/YYYY-MM-DD/ - Distance sensor logs.
- recordings/YYYY-MM-DD/ - Combined ROS 2 multi-topic bags.

## 🧹 Local Data Retention
1. Moves files to bags/uploaded/ after a successful upload.
2. Automatically deletes local files from bags/uploaded/ older than 7 days.