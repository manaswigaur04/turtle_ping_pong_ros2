import rclpy
from rclpy.node import Node
from turtlesim.srv import TeleportAbsolute, Spawn, SetPen
import math

class Turtle_Ping_Pong(Node):
    def __init__(self):
        super().__init__('ping_pong')

        # setting up turtlesim
        spawn = self.create_client(Spawn, '/spawn')
        spawn.wait_for_service(timeout_sec=2.0)

        # spawning the paddle turtle and tracing the path
        spawn.call_async(Spawn.Request(x=5.5, y=1.0, name='turtle2'))
        self.create_client(SetPen, '/turtle1/set_pen').call_async(SetPen.Request(width=1, off=0))
        self.create_client(SetPen, '/turtle2/set_pen').call_async(SetPen.Request(off=1))

        # teleportation clients for rendering
        self.teleport_ball = self.create_client(TeleportAbsolute, '/turtle1/teleport_absolute')
        self.teleport_paddle = self.create_client(TeleportAbsolute, '/turtle2/teleport_absolute')

        # kinematics of the system
        self.x_coordinate_ball = 5.5
        self.y_coordinate_ball = 5.5
        self.x_velocity_ball = 0.15
        self.y_velocity_ball = -0.15 
        self.create_timer(0.02, self.game_loop)

    def game_loop(self):
        # updating the position of the ball each loop
        self.x_coordinate_ball += self.x_velocity_ball
        self.y_coordinate_ball += self.y_velocity_ball

        x_coordinate_paddle = self.x_coordinate_ball
        if self.x_coordinate_ball > 10.5 or self.x_coordinate_ball < 0.5:
            self.x_velocity_ball *= -1
        if self.y_coordinate_ball > 10.5:
            self.y_velocity_ball *= -1
        if self.y_coordinate_ball <= 1.5 and abs(self.x_coordinate_ball - x_coordinate_paddle) < 1.5:
            self.y_velocity_ball = abs(self.y_velocity_ball)
        if self.y_coordinate_ball < 0:
            self.x_coordinate_ball, self.y_coordinate_ball = 5.5, 5.5
        ball_theta = math.atan2(self.y_velocity_ball, self.x_velocity_ball)
        self.teleport_ball.call_async(TeleportAbsolute.Request(x=self.x_coordinate_ball, y=self.y_coordinate_ball, theta=ball_theta))
        self.teleport_paddle.call_async(TeleportAbsolute.Request(x=x_coordinate_paddle, y=1.0, theta=0.0))

def main():
    rclpy.init()
    rclpy.spin(Turtle_Ping_Pong())

if __name__ == '__main__':
    main()
