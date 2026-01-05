import smbus2
import time

bus = smbus2.SMBus(1)
I2C_ADDR = 0x14
# 根据刚才的观察，数据在寄存器 16(高8位) 和 17(低8位)
REG_DIST_H = 16 
REG_DIST_L = 17

print("--- 容器内：超声波实测驱动 ---")

def get_distance_v4():
    try:
        # 读取连续的两个字节
        data = bus.read_i2c_block_data(I2C_ADDR, REG_DIST_H, 2)
        # 拼接高低位：距离 = (High << 8) | Low
        distance = (data[0] << 8) | data[1]
        return distance
    except Exception as e:
        print(f"I2C Read Error: {e}")
        return None

try:
    print("现在请在车前晃动手，看看距离是否变化...")
    while True:
        dist = get_distance_v4()
        if dist is not None:
            # 过滤掉一些固件未准备好时的极小值或极大值
            if 10 < dist < 3000:
                print(f"当前距离: {dist} mm  ({dist/10.0:.1f} cm)")
            else:
                print("检测中 (超出范围或信号不稳定)...")
        time.sleep(0.1)
except KeyboardInterrupt:
    print("\n测试结束")
