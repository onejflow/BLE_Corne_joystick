from kmk.keys import AX
from kmk.modules import Module
from analogio import AnalogIn

def get_voltage(pin):
    return (pin.value * 16) / 65536

class JOYstick(Module):
    def __init__(self, x, y):
        self.x_pin = AnalogIn(x)
        self.y_pin = AnalogIn(y)

        # 추가: 가속/감속 파라미터
        self.deadzone = 2
        self.accel = 0.45      # 가속 강도 (0~1)
        self.friction = 0.82   # 감속(클수록 더 오래 미끄러짐)
        self.max_step = 24     # 한 번에 보낼 최대 이동량
        self.input_gain = 2.0
        self.vx = 0.0
        self.vy = 0.0
        self.rx = 0.0
        self.ry = 0.0

    def during_bootup(self, keyboard):
        return

    def before_matrix_scan(self, keyboard):
        # 기존 입력 계산 유지
        x_value = int(get_voltage(self.x_pin)) - 8
        y_value = int(get_voltage(self.y_pin)) - 7

        # 기존 데드존 유지
        target_x = 0 if abs(x_value) <= self.deadzone else x_value * self.input_gain
        target_y = 0 if abs(y_value) <= self.deadzone else y_value * self.input_gain

        # 가속: 현재 속도가 목표값으로 점진적으로 따라감
        self.vx += (target_x - self.vx) * self.accel
        self.vy += (target_y - self.vy) * self.accel

        # 감속: 스틱 놓으면 서서히 멈춤
        if target_x == 0:
            self.vx *= self.friction
        if target_y == 0:
            self.vy *= self.friction

        # 속도 제한
        if self.vx > self.max_step:
            self.vx = self.max_step
        elif self.vx < -self.max_step:
            self.vx = -self.max_step

        if self.vy > self.max_step:
            self.vy = self.max_step
        elif self.vy < -self.max_step:
            self.vy = -self.max_step

        # 소수 누적 -> 저속에서도 끊김 감소
        self.rx += self.vx
        self.ry += self.vy
        move_x = int(self.rx)
        move_y = int(self.ry)
        self.rx -= move_x
        self.ry -= move_y

        if move_x:
            AX.X.move(keyboard, move_x)
        if move_y:
            AX.Y.move(keyboard, move_y)

    def after_matrix_scan(self, keyboard):
        return

    def before_hid_send(self, keyboard):
        return

    def after_hid_send(self, keyboard):
        return

    def on_powersave_enable(self, keyboard):
        return

    def on_powersave_disable(self, keyboard):
        return

