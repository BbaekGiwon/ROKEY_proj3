# watercup.py

import time
import rclpy
import DR_init
from DSR_ROBOT2 import movel
import numpy as np
import function as fun

# for single robot
ROBOT_ID = "dsr01"
ROBOT_MODEL = "m0609"
DR_init.__dsr__id = ROBOT_ID
DR_init.__dsr__model = ROBOT_MODEL
ON, OFF = 1, 0

def main(args=None):
    rclpy.init(args=args)
    node = rclpy.create_node("rokey_grip_simple", namespace=ROBOT_ID)
    DR_init.__dsr__node = node
    
    fun.setup_robot()

    fun.move_to_home()

    # --- 기준 포즈/오프셋 (단위: [mm, mm, mm, deg, deg, deg])
    CUP_POS = [904., 79., 114., 178.2, -135., -90.]
    DES_POS = [[876, 240., 82., 7., 137., 86.],
                [857., -240., 78., 0.5, 138., 78.],
                [665., 241., 82., 7, 137., 86.],
                [656., -240., 78., 0.5, 139., 78.]]
    OFFSET_Z = [0,0,-10,0,0,0] # 컵 위치 보정
    
    MOVE_UP  = [0, 0, 150, 0, 0, 0]
    
    cup_cnt = 4 # 1~4
    
    for i in range(cup_cnt):
        # 위치 초기화
        movel(fun.X(np.array(CUP_POS) + np.array(MOVE_UP)))

        # 컵 가지러 가기
        ############################################################################################
        movel(fun.X(np.array(CUP_POS) + np.array(OFFSET_Z) * i))             # 하강
        fun.grip_cup()                                                            # 집기
        movel(fun.X(np.array(CUP_POS) + np.array(MOVE_UP)))                  # 상승
        ############################################################################################

        # 목적지로 이동
        ############################################################################################
        movel(fun.X(np.array(DES_POS[i]) + np.array(MOVE_UP)))             # 수평 이동
        movel(fun.X(np.array(DES_POS[i])))
        
        # 컵 내려놓기
        fun.release()                                                      # 놓기
        
        movel(fun.X(np.array(DES_POS[i]) + np.array(MOVE_UP)))                   # 상승
        ############################################################################################
        
    rclpy.shutdown()
if __name__ == "__main__":
    main()