#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
draw_square.py
控制小海龟画出正方形的 ROS 2 节点。
原理：
    1. 向前直行一段时间（移动一条边）；
    2. 原地旋转约 90 度（约 1.57 弧度）；
    3. 重复上述两步 4 次，即可画出一个正方形。
"""

import time

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist


class DrawSquareNode(Node):
    """发布速度指令，让 turtlesim 小海龟画出正方形。"""

    def __init__(self):
        # 初始化节点，节点名称为 draw_square
        super().__init__('draw_square')

        # 创建发布者：
        #   话题名：/turtle1/cmd_vel
        #   消息类型：geometry_msgs/msg/Twist
        #   队列长度：10
        self.publisher = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)

        # 正方形每条边的直行时间（秒）
        self.straight_duration = 2.0
        # 旋转 90 度所用时间（秒），角速度 0.785 弧度/秒 -> 约 1.57 弧度
        self.turn_duration = 2.0
        # 线速度（向前直行）
        self.linear_speed = 1.0
        # 角速度（原地旋转）
        self.angular_speed = 0.785

    def move(self, linear, angular, duration):
        """持续发布指定的速度指令，持续 duration 秒。

        Args:
            linear: 线速度（向前为正）
            angular: 角速度（逆时针为正）
            duration: 持续发布的时间（秒）
        """
        twist = Twist()
        twist.linear.x = linear   # 线速度，向前直行
        twist.angular.z = angular  # 角速度，绕 z 轴旋转

        # 记录开始时间，用于控制发布时长
        start_time = time.time()
        # 计时器周期（秒），用于控制发布频率
        timer_period = 0.1

        while rclpy.ok():
            # 发布速度指令
            self.publisher.publish(twist)

            # 检查是否已经到达设定的持续时间
            if time.time() - start_time >= duration:
                break

            # 按固定周期发布，避免占用过多 CPU
            time.sleep(timer_period)

    def stop(self):
        """发布零速度指令，让海龟停下来。"""
        twist = Twist()  # 默认所有分量为 0
        self.publisher.publish(twist)

    def run(self):
        """主流程：直行 -> 旋转 90 度，重复 4 次画出正方形。"""
        # 让节点完成注册，确保话题可以正常发布
        time.sleep(1.0)

        self.get_logger().info('开始绘制正方形...')

        # 正方形有 4 条边，重复 4 次
        for i in range(4):
            self.get_logger().info(f'第 {i + 1} 条边：向前直行')
            # 向前直行，画出正方形的一条边
            self.move(self.linear_speed, 0.0, self.straight_duration)

            self.get_logger().info(f'第 {i + 1} 个角：原地旋转 90 度')
            # 原地旋转 90 度（约 1.57 弧度），转向下一条边
            self.move(0.0, self.angular_speed, self.turn_duration)

        # 结束后停止海龟
        self.stop()
        self.get_logger().info('正方形绘制完成！')


def main(args=None):
    """节点入口函数。"""
    rclpy.init(args=args)

    node = DrawSquareNode()
    try:
        node.run()
    except KeyboardInterrupt:
        # 用户手动中断时，停止海龟并正常退出
        node.stop()
        node.get_logger().info('用户中断，节点退出')
    finally:
        # 销毁节点并关闭 ROS 2
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
