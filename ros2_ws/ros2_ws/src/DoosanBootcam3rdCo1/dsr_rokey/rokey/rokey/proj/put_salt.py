# put_salt.py
# 고기에 소금, 후추 뿌리기

import time
import rclpy
import DR_init

import numpy as np


def put_salt(node=None):
    from DSR_ROBOT2 import movel, DR_TOOL, move_periodic
    from rokey.proj import function as fun
    
    fun.setup_robot()

    # --- 기준 포즈/오프셋 (단위: [mm, mm, mm, deg, deg, deg])
    SALT_POS = [699., -12., 33., 114., -179., -155.]
    START_POS = [365., -27., 193., 176., 179., 176.,]
    
    
    MOVE_UP_1  = [0, 0, 70, 0, 0, 0]

    fun.release()
    fun.move_to_home()

    # 소금 있는지 확인
    ############################################################################################
    fun.grip_salt_n_pepper()          # 집게 닫기
    movel(fun.X(np.array(SALT_POS) + np.array(MOVE_UP_1)), vel=100)      # 소금 위치로 이동
    
    if not fun.check_salt_n_pepper(): # 소금통이 없는 경우 return
        print("NO SALT!!")
        fun.move_to_home()
        fun.release()
        return
    
    movel(fun.X(np.array(SALT_POS) + np.array(MOVE_UP_1)), vel=100)      # 상승
    fun.release()
    ############################################################################################

    # 소금 잡기
    ############################################################################################
    movel(fun.X(np.array(SALT_POS)), vel=100)                        # 하강
    fun.grip_salt_n_pepper()                                # 소금 잡기
    movel(fun.X(np.array(SALT_POS) + np.array(MOVE_UP_1)), vel=100)  # 상승
    ############################################################################################

    # 소금 뿌리기 150,220
    ############################################################################################
    fun.move_to_home()                                                          
    movel(fun.X(np.array(START_POS)), vel=100)                                           # 소금 뿌리는 위치
    amp = [75.0, 110.0, 0.0, 0.0, 0.0, 30.0]
    period = [4.0, 8.0, 0.0, 0.0, 0.0, 2.5]
    move_periodic(amp=amp, period=period, atime=0.02, repeat=3, ref=DR_TOOL)    # 소금 뿌리기
    ############################################################################################

    # 소금 놓기
    ############################################################################################
    movel(fun.X(np.array(SALT_POS) + np.array(MOVE_UP_1)), vel=100)                      # 소금 위치로 이동
    movel(fun.X(np.array(SALT_POS)), vel=100)                                            # 하강
    fun.release()                                                               # 소금 놓기
    movel(fun.X(np.array(SALT_POS) + np.array(MOVE_UP_1)), vel=100)                      # 상승
    # fun.move_to_home()                                                          # 홈 이동
    ############################################################################################
        
if __name__ == "__main__":
    # for single robot
    ROBOT_ID = "dsr01"
    ROBOT_MODEL = "m0609"
    DR_init.__dsr__id = ROBOT_ID
    DR_init.__dsr__model = ROBOT_MODEL

    rclpy.init()
    node = rclpy.create_node("put_salt", namespace=ROBOT_ID)
    DR_init.__dsr__node = node

    put_salt()

    rclpy.shutdown()