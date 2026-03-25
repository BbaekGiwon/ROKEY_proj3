# GUI.py

#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton, QSpinBox, QVBoxLayout, QHBoxLayout,
    QStackedWidget, QGroupBox, QFormLayout, QComboBox, QSlider, QProgressBar, QMessageBox
)

import rclpy
import DR_init

from rokey.proj import place_cup # 컵 놓기
from rokey.proj import pour_water # 물 따르기
from rokey.proj import check_meat # 고기 놓기
from rokey.proj import place_meat # 고기 놓기
from rokey.proj import flip_meat # 고기 뒤집기
from rokey.proj import put_salt # 소금 뿌리기
from rokey.proj import put_pepper # 후추 뿌리기
from rokey.proj import bring_cooked_meat # 다 익은 고기 접시에 놓기

from threading import Thread # GUI랑 로봇 동작이랑 분리
import time

ROBOT_ID = "dsr01"
ROBOT_MODEL = "m0609"

class BBQApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("BBQ Arm Console")
        self.resize(720, 460)

        # 상태 보관
        self.people = 2
        self.servings = 2
        self.timer_running = False

        # 메인 스택
        self.stack = QStackedWidget()
        root = QVBoxLayout(self)
        root.addWidget(self.stack)

        # 1~5 페이지 생성
        self._init_page1()
        self._init_page2()
        self._init_page3()
        self._init_page4()
        self._init_page5()

    # ======================
    # 1) 상차림 페이지
    # ======================
    def _init_page1(self):
        page = QWidget()
        lay = QVBoxLayout(page)

        gb = QGroupBox("어서오세요! 몇분이신가요?")
        form = QFormLayout(gb)

        self.spin_people = QSpinBox()
        self.spin_people.setRange(1, 4)
        self.spin_people.setValue(2)

        self.btn_next_1 = QPushButton("다음")
        self.btn_next_1.clicked.connect(self._on_next_from_p1)

        form.addRow("인원 수", self.spin_people)
        form.addRow(self.btn_next_1)

        self.lbl_log_1 = QLabel("상태: 대기")
        self.lbl_log_1.setStyleSheet("color: #555;")

        lay.addWidget(gb)
        lay.addWidget(self.lbl_log_1)
        lay.addStretch(1)
        self.stack.addWidget(page)

    def _on_next_from_p1(self):
        self.people = int(self.spin_people.value())
        self.lbl_log_1.setText(f"상태: 상차림 시작 (인원={self.people})")

        # for Thread
        def worker():
            place_cup.place_cup(people_cnt=self.people) # 컵 놓기
            pour_water.pour_water(people_cnt=self.people) # 물 따르기

        self.thread_p1 = Thread(target=worker, daemon=True)
        self.thread_p1.start()

        # check Thread is done
        def check_done():
            if not self.thread_p1.is_alive():
                self.lbl_log_1.setText("상태: 상차림 완료 ✅")
                self.timer_p1.stop()
                self.stack.setCurrentIndex(1)
        
        self.timer_p1 = QTimer()
        self.timer_p1.timeout.connect(check_done)
        self.timer_p1.start(500)
        
        # self.stack.setCurrentIndex(1)

        # for unit test
        # flip_meat.flip_meat(serv_cnt=self.people) # 고기 뒤집기
        # bring_cooked_meat.bring_cooked_meat(serv_cnt=self.people)


        

    # ======================
    # 2) 인분 설정 페이지 (메뉴 고정: 삼겹살)
    # ======================
    def _init_page2(self):
        page = QWidget()
        lay = QVBoxLayout(page)

        gb = QGroupBox("주문하실 양을 선택해 주세요")
        form = QFormLayout(gb)

        self.lbl_menu_fixed = QLabel("삼겹살")
        self.spin_servings = QSpinBox()
        self.spin_servings.setRange(1, 2)
        self.spin_servings.setValue(2)

        self.btn_next_2 = QPushButton("다음")
        self.btn_next_2.clicked.connect(self._on_next_from_p2)

        form.addRow("메뉴", self.lbl_menu_fixed)
        form.addRow("인분 수", self.spin_servings)
        form.addRow(self.btn_next_2)

        self.lbl_log_2 = QLabel("상태: 대기")
        self.lbl_log_2.setStyleSheet("color: #555;")

        lay.addWidget(gb)
        lay.addWidget(self.lbl_log_2)
        lay.addStretch(1)
        self.stack.addWidget(page)

    def _on_next_from_p2(self):
        self.servings = int(self.spin_servings.value())
        self.lbl_log_2.setText(f"상태: 삼겹살 {self.servings}인분 오는 중")
        self.stack.setCurrentIndex(2)

        

    # ======================
    # 3) 고기 대기 화면
    # ======================
    def _init_page3(self):
        page = QWidget()
        lay = QVBoxLayout(page)

        title = QLabel("삼겹살 도착 대기 중…")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size:18px; font-weight:bold;")

        self.btn_arrived = QPushButton("삼겹살 도착!")
        self.btn_arrived.setStyleSheet("font-size:16px; padding:10px;")
        self.btn_arrived.clicked.connect(self._on_next_from_p3)

        lay.addStretch(1)
        lay.addWidget(title)
        lay.addWidget(self.btn_arrived, alignment=Qt.AlignCenter)
        lay.addStretch(2)
        self.stack.addWidget(page)

    def _on_next_from_p3(self):
        self.btn_arrived.setEnabled(False)
        self.btn_arrived.setText("확인 중…")
        self._meat_ok = None

        def worker():
            try:
                self._meat_ok = check_meat.check_meat(serv_cnt=self.servings)
            except Exception:
                self._meat_ok = False

        self._meat_thread = Thread(target=worker, daemon=True)
        self._meat_thread.start()

        def poll():
            if self._meat_ok is None:
                return
            self.timer_p3.stop()
            self.btn_arrived.setEnabled(True)
            self.btn_arrived.setText("삼겹살 도착!")
            if self._meat_ok:
                self.stack.setCurrentIndex(3)
                self.start_cooking()
            else:
                QMessageBox.warning(self, "경고", "고기가 감지되지 않았습니다.\n접시에 고기를 놓아주세요.")

        self.timer_p3 = QTimer(self)
        self.timer_p3.timeout.connect(poll)
        self.timer_p3.start(100)
    # ====================
    # 실제 굽기 동작 시작
    # ====================
    def start_cooking(self):
        def worker():
            # time.sleep(5)
            place_meat.place_meat(serv_cnt=self.servings) # 고기 놓기
            put_salt.put_salt() # 소금 뿌리기
            flip_meat.flip_meat(serv_cnt=self.servings) # 고기 뒤집기
            put_pepper.put_pepper() # 후추 뿌리기
            bring_cooked_meat.bring_cooked_meat(serv_cnt=self.servings) # 고기 접시로 가져오기
        self.thread_p4 = Thread(target=worker, daemon=True)
        self.thread_p4.start()

        def check_done():
            if not self.thread_p4.is_alive():
                self.lbl_log_4.setText("상태: 고기 굽기 완료 ✅")
                self.timer_p4.stop()
                self.stack.setCurrentIndex(4)

        self.timer_p4 = QTimer()
        self.timer_p4.timeout.connect(check_done)
        self.timer_p4.start(500)
    
    # ======================
    # 4) 고기 굽기 화면
    # ======================
    def _init_page4(self):
        page = QWidget()
        lay = QVBoxLayout(page)

        self.lbl_log_4 = QLabel("로봇이 고기 굽는 중…")
        self.lbl_log_4.setAlignment(Qt.AlignCenter)
        self.lbl_log_4.setStyleSheet("font-size:20px;")

        lay.addStretch(1)
        lay.addWidget(self.lbl_log_4)
        lay.addStretch(2)
        self.stack.addWidget(page)

    # ======================
    # 5) 완료 페이지
    # ======================
    def _init_page5(self):
        page = QWidget()
        lay = QVBoxLayout(page)

        done = QLabel("고기가 다 구워졌습니다!")
        done.setAlignment(Qt.AlignCenter)
        done.setStyleSheet("font-size:22px; font-weight:bold;")

        sub = QLabel("맛있게 드세요 😋")
        sub.setAlignment(Qt.AlignCenter)
        sub.setStyleSheet("color:#555;")

        lay.addStretch(1)
        lay.addWidget(done)
        lay.addWidget(sub)
        lay.addStretch(2)
        self.stack.addWidget(page)


def main():
    # ----------------------------------------------------------------
    # ROS2 초기화 및 Node 생성 → 기능함수들이 재사용하도록 함
    # ----------------------------------------------------------------
    rclpy.init()
    node = rclpy.create_node("bbq_gui_node", namespace=ROBOT_ID)
    DR_init.__dsr__id = ROBOT_ID
    DR_init.__dsr__model = ROBOT_MODEL
    DR_init.__dsr__node = node
    # ----------------------------------------------------------------


    app = QApplication(sys.argv)
    gui = BBQApp()
    gui.show()

    ret = app.exec_()
    rclpy.shutdown()
    sys.exit(ret)


if __name__ == "__main__":
    main()
