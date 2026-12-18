"""
Mecanum Drive
=============
This driver is for the mecanum drive on the Hiwonder Rasadapter 4.

.. autoclass:: MecanumChassis
    :members:
"""

from warnings import warn

from .motor import motors

from numpy import cos, sin, pi, sqrt
from math import atan


class MecanumChassis:
    """Move the mecanum robot using polar coordinates.

    Parameters
    ----------
    a : float, default=67
    b : float, default=59
    wheel_diameter : float, default=65 (mm)
    motors : Motors, optional
    """
    a = 67  # mm
    b = 59  # mm
    WHEEL_DIAMETER = 65  # mm

    def __init__(self, a=None, b=None, wheel_diameter=None, motors=motors):
        if a is not None:
            self.a = a
        if b is not None:
            self.b = b
        if wheel_diameter is not None:
            self.wheel_diameter = wheel_diameter
        self.motors = motors
        self._velocity = 0
        self._direction = 0
        self._angular_rate = 0

    def reset(self):
        """Stop the motors."""
        self.motors.stop()

        self._velocity = 0
        self._direction = 0
        self._angular_rate = 0

    def stop(self):
        """Stop the motors."""
        self.reset()

    def set_velocity(self, velocity, direction, angular_rate, fake=False):
        """
        Use polar coordinates to control moving

        ::

                       90 deg
            motor1 fl|  ↑  |fr motor2
            180      |     |        0 deg
            motor3 rl|     |rr motor4
                       270

        Parameters
        ----------
        velocity: float
            velocity in mm/s.
            velocity is constrained to [-100, 100].
        direction: float
            direction in degrees.
            0 is strafe right, 90 is forwards (see above diagram).
        angular_rate: float
            angular rotation rate in degrees/s.
            is constrained to roughly [-0.794, 0.794]
        fake: bool, default=False
            if True, do not set motor speeds.
        """
        rad_per_deg = pi / 180
        vx = velocity * cos(direction * rad_per_deg)
        vy = velocity * sin(direction * rad_per_deg)
        vp = -angular_rate * (self.a + self.b)
        fl = int(vy + vx - vp)
        fr = int(vy - vx + vp)
        rl = int(vy - vx - vp)
        rr = int(vy + vx + vp)
        if fake:
            return
        self.motors.speeds = [-fl, fr, -rl, rr]  # set speeds
        self._velocity = velocity
        self._direction = direction
        self._angular_rate = angular_rate

    def translation(self, velocity_x, velocity_y, fake=False):
        velocity = sqrt(velocity_x ** 2 + velocity_y ** 2)
        if velocity_x == 0:
            direction = 90 if velocity_y >= 0 else 270  # pi/2 90deg, (pi * 3) / 2  270deg
        else:
            if velocity_y == 0:
                direction = 0 if velocity_x > 0 else 180
            else:
                direction = atan(velocity_y / velocity_x)  # θ=arctan(y/x) (x!=0)
                direction = direction * 180 / pi
                if velocity_x < 0:
                    direction += 180
                else:
                    if velocity_y < 0:
                        direction += 360
        if fake:
            return velocity, direction
        else:
            return self.set_velocity(velocity, direction, 0)


def get_default_chassis():
    return MecanumChassis(4)


#: The default chassis instance.
chassis: MecanumChassis

try:
    chassis = get_default_chassis()
except Exception as e:
    chassis = None
    warn(str(e), ImportWarning, stacklevel=2)
