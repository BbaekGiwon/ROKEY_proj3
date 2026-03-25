# flip_meat.py
# 불판의 고기를 개수에 따라 뒤집는다

import time
import rclpy
import DR_init
import numpy as np


def flip_meat(node=None, serv_cnt=2):
    from DSR_ROBOT2 import movel, movesx, movec, DR_MV_ORI_FIXED
    from rokey.proj import function as fun

    # --- 기준 포즈/오프셋 (단위: [mm, mm, mm, deg, deg, deg])
    MEAT_POS = [416., 82., 42., 176., 121., -175.]      # 불판에 고기가 있는 위치        
    TRANSIT_POS = [469.3, 82., 35.1, 3.3, -149.2, -2.3] # 고기 잡기 전 경유 위치
    DES_POS = [419., 86., 185., 16., -180., 12.59]      # 고기를 놓는 위치
    DES_C_POS = [[283., 86., 104., 60., -180., 56.4], [260., 86., 0., 34.7, 180., 31.]] # 고기 내려놓는 움직임
    
    OFFSET_X = [50, 0, 0, 0, 0, 0]   # 고기 놓기 전 경유 OFFSET
    OFFSET_Y = [0,-190,0,0,0,0]      # 두 번째 행동을 위한 OFFSET
    MOVE_UP_2  = [0, 0, 50, 0, 0, 0] # movec용 상승 OFFSET

    # 세팅
    fun.setup_robot()
    fun.release()
    fun.move_to_home()
    
    
    # 고기 불판에 놓기
    for i in range(serv_cnt):
        # 고기 잡기
        ############################################################################################
        fun.move_to_home()                                                  # 위치 초기화
        sx_list = [fun.X(np.array(TRANSIT_POS) +np.array(OFFSET_Y) * i),      
                 fun.X(np.array(MEAT_POS) + np.array(OFFSET_Y) * i)]
        movesx(sx_list, time=5)                                               # 고기 위치로 이동
        fun.grip_meat()                                                     # 고기 잡기
        ############################################################################################

        # 고기 뒤집기
        ############################################################################################
        movel(fun.X(np.array(DES_POS) + np.array(MOVE_UP_2) + np.array(OFFSET_Y) * i + np.array(OFFSET_X)), vel=100)     # 뒤집기 전 경유
        movel(fun.X(np.array(DES_POS) + np.array(OFFSET_Y) * i + np.array(OFFSET_X)), vel=100)                           # 하강
        movel(fun.X(np.array(DES_POS) + np.array(OFFSET_Y) * i), vel=100)                                                # 뒤집는 위치로 이동
        movec(fun.X(np.array(DES_C_POS[0]) + np.array(OFFSET_Y) * i), 
                  fun.X(np.array(DES_C_POS[1]) + np.array(OFFSET_Y) * i), angle=75)                                                                                 # 고기 뒤집기
        fun.release()                                                                                           # 고기 놓기
        ############################################################################################
    
        
if __name__ == "__main__":
    # for single robot
    ROBOT_ID = "dsr01"
    ROBOT_MODEL = "m0609"
    DR_init.__dsr__id = ROBOT_ID
    DR_init.__dsr__model = ROBOT_MODEL

    rclpy.init()
    node = rclpy.create_node("flip_meat", namespace=ROBOT_ID)
    DR_init.__dsr__node = node

    flip_meat()

    rclpy.shutdown()