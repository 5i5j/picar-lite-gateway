import rclpy
from rclpy.node import Node
from std_msgs.msg import Int32
import smbus2

class UltrasonicNode(Node):
    def __init__(self):
        super().__init__('ultrasonic_driver')
        self.publisher_ = self.create_publisher(Int32, 'robot/ultrasonic/distance', 10)
        self.timer = self.create_timer(0.1, self.timer_callback) # 10Hz
        self.bus = smbus2.SMBus(1)
        self.address = 0x14

    def timer_callback(self):
        try:
            # 读取寄存器 16 和 17
            data = self.bus.read_i2c_block_data(self.address, 16, 2)
            dist = (data[0] << 8) | data[1]
            
            msg = Int32()
            msg.data = dist
            self.publisher_.publish(msg)
            
            # 调试日志
            if dist < 3000:
                self.get_logger().info(f'Publishing distance: {dist} mm')
        except Exception as e:
            self.get_logger().error(f'I2C Error: {e}')

def main(args=None):
    rclpy.init(args=args)
    node = UltrasonicNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
