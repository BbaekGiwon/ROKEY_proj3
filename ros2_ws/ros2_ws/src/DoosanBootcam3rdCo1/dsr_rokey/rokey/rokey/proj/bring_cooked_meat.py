# bring_cooked_meat.py
# 다 구워진 고기를 접시로 옮긴다

import time
import rclpy
import DR_init

import numpy as np


def bring_cooked_meat(node=None, serv_cnt=2):
    from DSR_ROBOT2 import movel, movesx, movec, DR_MV_ORI_FIXED
    from rokey.proj import function as fun

    # --- 기준 포즈/오프셋 (단위: [mm, mm, mm, deg, deg, deg])
    MEAT_POS = [337., 73.6, 14., 10.9, 180., 101.5]         # 불판 위 고기 위치
    DES_POS = [701., 118., 53.8, 91.1, 175.7, -174.5]       # 접시 위치

    OFFSET_Y_1 = [0,-190,0,0,0,0]                             # 두 번째 행동 OFFSET for 불판
    OFFSET_Y_2 = [0,-230,0,0,0,0]                             # 두 번째 행동 OFFSET for 접시
    MOVE_UP_1  = [0, 0, 200, 0, 0, 0]                       # 고기 집을 때 상승
    MOVE_UP_2  = [0, 0, 160, 0, 0, 0]                       # 고기 놓을 때 상승

    # 세팅
    fun.setup_robot()
    fun.move_to_home()
    fun.release()
    
    # 고기 접시에 놓기
    for i in range(serv_cnt):
        # 고기 잡기
        ############################################################################################
        movel(fun.X(np.array(MEAT_POS) + np.array(MOVE_UP_1) + np.array(OFFSET_Y_1) * i), vel=100)       # 고기 위치로 이동
        movel(fun.X(np.array(MEAT_POS) + np.array(OFFSET_Y_1) * i), vel=100)                             # 하강
        fun.grip_meat()                                                                         # 고기 잡기
        movel(fun.X(np.array(MEAT_POS) + np.array(MOVE_UP_1) + np.array(OFFSET_Y_1) * i), vel=100)       # 상승
        ############################################################################################

        # 고기 놓기
        ############################################################################################
        movel(fun.X(np.array(DES_POS) + np.array(MOVE_UP_2) + np.array(OFFSET_Y_2) * i), vel=100)        # 접시 위치로 이동
        movel(fun.X(np.array(DES_POS) + np.array(OFFSET_Y_2) * i), vel=100)                              # 하강
        fun.force_control()                                                                     # 힘제어
        fun.release()                                                                           # 놓기
        ############################################################################################
    
    fun.move_to_home()                                                                          # 홈으로 이동
    
        
if __name__ == "__main__":
    # for single robot
    ROBOT_ID = "dsr01"
    ROBOT_MODEL = "m0609"
    DR_init.__dsr__id = ROBOT_ID
    DR_init.__dsr__model = ROBOT_MODEL

    rclpy.init()
    node = rclpy.create_node("bring_cooked_meat", namespace=ROBOT_ID)
    DR_init.__dsr__node = node

    bring_cooked_meat()

    rclpy.shutdown()