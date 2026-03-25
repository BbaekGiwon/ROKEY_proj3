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
from rokey.proj import place_meat # 고기 놓기
from rokey.proj import flip_meat # 고기 뒤집기
from rokey.proj import put_salt_n_pepper # 소금, 후추 뿌리기
from rokey.proj import bring_cooked_meat # 다 익은 고기 접시에 놓기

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
        self.per_side_sec = 60  # 한 면 시간(초)
        self.total_time = 0
        self.remaining = 0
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

        # 하단 버튼(옵션: 긴급정지 느낌)
        btn_row = QHBoxLayout()
        self.btn_home = QPushButton("처음으로")
        self.btn_home.clicked.connect(lambda: self.stack.setCurrentIndex(0))
        btn_row.addStretch(1)
        btn_row.addWidget(self.btn_home)
        root.addLayout(btn_row)

        # 타이머
        self.timer = QTimer(self)
        self.timer.setInterval(1000)
        self.timer.timeout.connect(self._on_tick)

    # ======================
    # 1) 상차림 페이지
    # ======================
    def _init_page1(self):
        page = QWidget()
        lay = QVBoxLayout(page)

        gb = QGroupBox("1) 상차림: 인원수에 맞춰 컵 배치 + 물 따르기")
        form = QFormLayout(gb)

        self.spin_people = QSpinBox()
        self.spin_people.setRange(1, 4)
        self.spin_people.setValue(2)

        self.btn_next_1 = QPushButton("다음 (상차림 시작)")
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
        # 여기서 실제로는 상차림 시작 신호를 보낼 수 있음. 지금은 로그만.
        self.lbl_log_1.setText(f"상태: 상차림 시작 (인원={self.people})")
        
        place_cup.place_cup(people_cnt=self.people) # 컵 놓기
        pour_water.pour_water(people_cnt=self.people) # 물 따르기
        
        # for unit test
        # flip_meat.flip_meat(serv_cnt=self.people) # 고기 뒤집기
        # bring_cooked_meat.bring_cooked_meat(serv_cnt=self.people)


        self.stack.setCurrentIndex(1)

    # ======================
    # 2) 인분 설정 페이지 (메뉴 고정: 삼겹살)
    # ======================
    def _init_page2(self):
        page = QWidget()
        lay = QVBoxLayout(page)

        gb = QGroupBox("2) 굽기 준비: 메뉴=삼겹살(고정), 인분 수 설정")
        form = QFormLayout(gb)

        self.lbl_menu_fixed = QLabel("삼겹살")
        self.spin_servings = QSpinBox()
        self.spin_servings.setRange(1, 2)
        self.spin_servings.setValue(2)

        self.btn_next_2 = QPushButton("다음 (삼겹살 도착 대기)")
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
        self.lbl_log_2.setText(f"상태: 인분 설정 완료 (인분={self.servings}) → 대기로 이동")

        place_meat.place_meat(serv_cnt=self.servings) # 고기 놓기
        put_salt_n_pepper.put_salt_n_pepper(serv_cnt=self.people) # 소금, 후추 뿌리기
        flip_meat.flip_meat(serv_cnt=self.servings) # 고기 뒤집기
        put_salt_n_pepper.put_salt_n_pepper(serv_cnt=self.people) # 소금, 후추 뿌리기

        self.stack.setCurrentIndex(2)

    # ======================
    # 3) 삼겹살 도착 대기 페이지
    # ======================
    def _init_page3(self):
        page = QWidget()
        lay = QVBoxLayout(page)

        title = QLabel("3) 삼겹살 도착 대기 중…")
        title.setStyleSheet("font-size:18px; font-weight:bold;")
        title.setAlignment(Qt.AlignCenter)

        self.btn_arrived = QPushButton("삼겹살 도착!")
        self.btn_arrived.setStyleSheet("font-size:16px; padding:10px;")
        self.btn_arrived.clicked.connect(lambda: self.stack.setCurrentIndex(3))

        tips = QLabel("※ 실제 시스템에서는 센서/피드백 신호로 자동 전환 가능")
        tips.setAlignment(Qt.AlignCenter)
        tips.setStyleSheet("color:#777;")

        lay.addStretch(1)
        lay.addWidget(title)
        lay.addSpacing(10)
        lay.addWidget(self.btn_arrived, alignment=Qt.AlignCenter)
        lay.addSpacing(6)
        lay.addWidget(tips)
        lay.addStretch(2)
        self.stack.addWidget(page)

    # ======================
    # 4) 굽기 페이지 (한 면 시간 선택 → 2면 합계 자동 타이머)
    # ======================
    def _init_page4(self):
        page = QWidget()
        lay = QVBoxLayout(page)

        gb = QGroupBox("4) 굽기: 한 면 굽는 시간 선택 (30초~3분, 30초 간격)")
        form = QFormLayout(gb)

        # 30, 60, 90, 120, 150, 180
        self.combo_time = QComboBox()
        times = [30, 60, 90, 120, 150, 180]
        for t in times:
            self.combo_time.addItem(f"{t} 초", t)
        self.combo_time.setCurrentIndex(1)  # 기본 60초

        self.btn_start_grill = QPushButton("굽기 시작")
        self.btn_start_grill.clicked.connect(self._start_grill)

        form.addRow("한 면 시간", self.combo_time)
        form.addRow(self.btn_start_grill)

        # 진행 표시
        self.lbl_side = QLabel("상태: 대기")
        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)

        self.lbl_remain = QLabel("남은 시간: -")
        self.lbl_remain.setStyleSheet("color:#555;")

        lay.addWidget(gb)
        lay.addWidget(self.lbl_side)
        lay.addWidget(self.progress)
        lay.addWidget(self.lbl_remain)
        lay.addStretch(1)
        self.stack.addWidget(page)

    def _start_grill(self):
        if self.timer_running:
            return
        self.per_side_sec = int(self.combo_time.currentData())
        # 총 2면 기준
        self.total_time = self.per_side_sec * 2
        self.remaining = self.total_time
        self.timer_running = True
        self.btn_start_grill.setEnabled(False)
        self.combo_time.setEnabled(False)
        self._update_grill_ui(initial=True)
        self.timer.start()

    def _on_tick(self):
        if not self.timer_running:
            return
        self.remaining -= 1
        self._update_grill_ui()
        if self.remaining <= 0:
            self.timer.stop()
            self.timer_running = False
            # 자동으로 완료 페이지로 이동
            self.stack.setCurrentIndex(4)
            # 다음 시작을 대비해 버튼/선택 복구
            self.btn_start_grill.setEnabled(True)
            self.combo_time.setEnabled(True)
            self.progress.setValue(100)

    def _update_grill_ui(self, initial=False):
        # 절반 경계(면 반전)
        side_change = self.per_side_sec
        current_side = 1 if self.remaining > (self.total_time - side_change) else (2 if self.remaining > 0 else 2)

        if initial:
            self.lbl_side.setText(f"상태: 굽기 시작 (한 면 {self.per_side_sec}초, 총 {self.total_time}초)")
        else:
            if self.remaining > self.per_side_sec:
                self.lbl_side.setText(f"상태: 1면 굽는 중…")
            elif self.remaining > 0:
                self.lbl_side.setText(f"상태: 2면 굽는 중…")
            else:
                self.lbl_side.setText("상태: 굽기 완료")

        # 진행률
        elapsed = self.total_time - self.remaining
        pct = int((elapsed / max(1, self.total_time)) * 100)
        self.progress.setValue(pct)

        # 남은 시간 표시
        mm = self.remaining // 60
        ss = self.remaining % 60
        self.lbl_remain.setText(f"남은 시간: {mm:02d}:{ss:02d}")

    # ======================
    # 5) 완료 페이지
    # ======================
    def _init_page5(self):
        page = QWidget()
        lay = QVBoxLayout(page)

        done = QLabel("5) 고기가 다 구워졌습니다!")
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
