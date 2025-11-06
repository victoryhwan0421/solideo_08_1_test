"""
시스템 리소스 실시간 모니터링 애플리케이션
PyQt5를 사용한 GUI 애플리케이션
"""

import sys
import numpy as np
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                              QHBoxLayout, QPushButton, QLabel, QFileDialog,
                              QMessageBox, QGridLayout, QGroupBox)
from PyQt5.QtCore import QTimer, Qt
from PyQt5.QtGui import QFont
import pyqtgraph as pg
from datetime import datetime
import time

from resource_monitor import ResourceMonitor
from pdf_generator import PDFGenerator


class SystemMonitorApp(QMainWindow):
    """시스템 모니터링 메인 애플리케이션"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle('System Resource Monitor')
        self.setGeometry(100, 100, 1400, 900)

        # 리소스 모니터 초기화
        self.monitor = ResourceMonitor(max_data_points=120)  # 60초 * 2

        # PDF 생성기 초기화
        self.pdf_generator = PDFGenerator()

        # 타이머 설정
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_data)
        self.update_timer.start(500)  # 0.5초마다 업데이트

        # 기록 타이머 (1분 기록용)
        self.record_timer = None
        self.record_start_time = None
        self.is_recording = False
        self.recording_data = None

        # UI 초기화
        self.init_ui()

    def init_ui(self):
        """UI 초기화"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)

        # 제목
        title_label = QLabel('System Resource Monitor')
        title_font = QFont()
        title_font.setPointSize(18)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title_label)

        # 현재 통계 표시 영역
        stats_group = self.create_stats_group()
        main_layout.addWidget(stats_group)

        # 그래프 영역
        graph_layout = QGridLayout()

        # CPU 그래프
        self.cpu_plot = self.create_plot('CPU Usage (%)', 'Time (s)', 'Usage (%)')
        self.cpu_curve = self.cpu_plot.plot(pen=pg.mkPen(color='b', width=2))
        graph_layout.addWidget(self.cpu_plot, 0, 0)

        # 메모리 그래프
        self.mem_plot = self.create_plot('Memory Usage (%)', 'Time (s)', 'Usage (%)')
        self.mem_curve = self.mem_plot.plot(pen=pg.mkPen(color='g', width=2))
        graph_layout.addWidget(self.mem_plot, 0, 1)

        # 디스크 그래프
        self.disk_plot = self.create_plot('Disk Usage (%)', 'Time (s)', 'Usage (%)')
        self.disk_curve = self.disk_plot.plot(pen=pg.mkPen(color='m', width=2))
        graph_layout.addWidget(self.disk_plot, 1, 0)

        # 네트워크 그래프 (송신/수신)
        self.net_plot = self.create_plot('Network Speed (Mbps)', 'Time (s)', 'Speed (Mbps)')
        self.net_sent_curve = self.net_plot.plot(pen=pg.mkPen(color='c', width=2), name='Upload')
        self.net_recv_curve = self.net_plot.plot(pen=pg.mkPen(color='y', width=2), name='Download')
        self.net_plot.addLegend()
        graph_layout.addWidget(self.net_plot, 1, 1)

        # CPU 온도 그래프
        self.temp_plot = self.create_plot('CPU Temperature (C)', 'Time (s)', 'Temp (C)')
        self.temp_curve = self.temp_plot.plot(pen=pg.mkPen(color='r', width=2))
        graph_layout.addWidget(self.temp_plot, 2, 0)

        # 빈 공간 (향후 확장용)
        placeholder_label = QLabel('Reserved for Future Use')
        placeholder_label.setAlignment(Qt.AlignCenter)
        placeholder_label.setStyleSheet('border: 2px dashed #ccc; padding: 20px;')
        graph_layout.addWidget(placeholder_label, 2, 1)

        main_layout.addLayout(graph_layout)

        # 버튼 영역
        button_layout = QHBoxLayout()

        self.record_button = QPushButton('Start 1-Minute Recording')
        self.record_button.setStyleSheet('''
            QPushButton {
                background-color: #4CAF50;
                color: white;
                padding: 10px;
                font-size: 14px;
                font-weight: bold;
                border: none;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:disabled {
                background-color: #cccccc;
            }
        ''')
        self.record_button.clicked.connect(self.start_recording)
        button_layout.addWidget(self.record_button)

        self.record_status_label = QLabel('')
        self.record_status_label.setAlignment(Qt.AlignCenter)
        self.record_status_label.setStyleSheet('font-size: 14px; font-weight: bold; color: #FF5722;')
        button_layout.addWidget(self.record_status_label)

        main_layout.addLayout(button_layout)

    def create_stats_group(self):
        """현재 통계 표시 그룹 생성"""
        group = QGroupBox('Current Statistics')
        layout = QGridLayout()

        # 라벨들 초기화
        self.cpu_label = QLabel('CPU: 0.0%')
        self.mem_label = QLabel('Memory: 0.0% (0.0/0.0 GB)')
        self.disk_label = QLabel('Disk: 0.0% (0.0/0.0 GB)')
        self.net_sent_label = QLabel('Upload: 0.00 Mbps')
        self.net_recv_label = QLabel('Download: 0.00 Mbps')
        self.temp_label = QLabel('CPU Temp: N/A')
        self.time_label = QLabel('Time: --:--:--')

        # 스타일 적용
        label_style = 'font-size: 13px; padding: 5px; background-color: #f0f0f0; border-radius: 3px;'
        for label in [self.cpu_label, self.mem_label, self.disk_label,
                     self.net_sent_label, self.net_recv_label, self.temp_label, self.time_label]:
            label.setStyleSheet(label_style)

        # 레이아웃 배치
        layout.addWidget(self.cpu_label, 0, 0)
        layout.addWidget(self.mem_label, 0, 1)
        layout.addWidget(self.disk_label, 0, 2)
        layout.addWidget(self.net_sent_label, 1, 0)
        layout.addWidget(self.net_recv_label, 1, 1)
        layout.addWidget(self.temp_label, 1, 2)
        layout.addWidget(self.time_label, 2, 0, 1, 3)

        group.setLayout(layout)
        return group

    def create_plot(self, title, x_label, y_label):
        """그래프 위젯 생성"""
        plot = pg.PlotWidget()
        plot.setTitle(title, size='12pt')
        plot.setLabel('bottom', x_label)
        plot.setLabel('left', y_label)
        plot.showGrid(x=True, y=True, alpha=0.3)
        plot.setBackground('w')
        return plot

    def update_data(self):
        """데이터 업데이트 및 그래프 갱신"""
        # 리소스 데이터 업데이트
        self.monitor.update()

        # 현재 통계 가져오기
        stats = self.monitor.get_current_stats()
        if not stats:
            return

        # 통계 라벨 업데이트
        self.cpu_label.setText(f"CPU: {stats['cpu_percent']:.1f}%")
        self.mem_label.setText(
            f"Memory: {stats['memory_percent']:.1f}% "
            f"({stats['memory_used_gb']:.2f}/{stats['memory_total_gb']:.2f} GB)"
        )
        self.disk_label.setText(
            f"Disk: {stats['disk_percent']:.1f}% "
            f"({stats['disk_used_gb']:.2f}/{stats['disk_total_gb']:.2f} GB)"
        )
        self.net_sent_label.setText(f"Upload: {stats['network_sent_mbps']:.2f} Mbps")
        self.net_recv_label.setText(f"Download: {stats['network_recv_mbps']:.2f} Mbps")

        if stats['cpu_temp'] > 0:
            self.temp_label.setText(f"CPU Temp: {stats['cpu_temp']:.1f} C")
        else:
            self.temp_label.setText("CPU Temp: N/A")

        self.time_label.setText(f"Time: {stats['timestamp']}")

        # 그래프 업데이트 (최근 60초 데이터만)
        history = self.monitor.get_history()
        if history['timestamps']:
            # 시간 축 생성 (상대 시간, 초 단위)
            current_time = history['timestamps'][-1]
            time_axis = [(t - current_time) for t in history['timestamps']]

            # CPU 그래프
            self.cpu_curve.setData(time_axis, history['cpu_percent'])
            self.cpu_plot.setXRange(-60, 0)
            self.cpu_plot.setYRange(0, 100)

            # 메모리 그래프
            self.mem_curve.setData(time_axis, history['memory_percent'])
            self.mem_plot.setXRange(-60, 0)
            self.mem_plot.setYRange(0, 100)

            # 디스크 그래프
            self.disk_curve.setData(time_axis, history['disk_percent'])
            self.disk_plot.setXRange(-60, 0)
            self.disk_plot.setYRange(0, 100)

            # 네트워크 그래프
            self.net_sent_curve.setData(time_axis, history['network_sent_mbps'])
            self.net_recv_curve.setData(time_axis, history['network_recv_mbps'])
            self.net_plot.setXRange(-60, 0)

            # CPU 온도 그래프
            self.temp_curve.setData(time_axis, history['cpu_temp'])
            self.temp_plot.setXRange(-60, 0)

        # 기록 중일 때 남은 시간 표시
        if self.is_recording and self.record_start_time:
            elapsed = time.time() - self.record_start_time
            remaining = max(0, 60 - elapsed)
            self.record_status_label.setText(f'Recording... Remaining: {remaining:.1f}s')

    def start_recording(self):
        """1분 기록 시작"""
        if self.is_recording:
            return

        self.is_recording = True
        self.record_start_time = time.time()
        self.record_button.setEnabled(False)
        self.record_status_label.setText('Recording... Remaining: 60.0s')

        # 새로운 모니터 인스턴스로 데이터 수집
        self.recording_data = ResourceMonitor(max_data_points=120)

        # 60초 후 기록 종료
        QTimer.singleShot(60000, self.finish_recording)

    def finish_recording(self):
        """1분 기록 완료 및 PDF 생성"""
        self.is_recording = False
        self.record_button.setEnabled(True)
        self.record_status_label.setText('')

        # 데이터 수집 (최근 60초)
        history = self.monitor.get_history()

        # 통계 계산
        stats_summary = self.calculate_statistics(history)

        # 파일 저장 대화상자
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save PDF Report",
            f"system_monitor_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
            "PDF Files (*.pdf)"
        )

        if file_path:
            try:
                # PDF 생성
                self.pdf_generator.generate_report(history, stats_summary, file_path)

                # 완료 메시지
                QMessageBox.information(self, "Success", "Recording Completed!\n\nPDF report has been saved successfully.")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to generate PDF:\n{str(e)}")

    def calculate_statistics(self, history):
        """통계 계산"""
        stats = {}

        if history['cpu_percent']:
            stats['cpu_avg'] = np.mean(history['cpu_percent'])
            stats['cpu_min'] = np.min(history['cpu_percent'])
            stats['cpu_max'] = np.max(history['cpu_percent'])

        if history['memory_percent']:
            stats['mem_avg'] = np.mean(history['memory_percent'])
            stats['mem_min'] = np.min(history['memory_percent'])
            stats['mem_max'] = np.max(history['memory_percent'])

        if history['memory_used_gb']:
            stats['mem_used_avg'] = np.mean(history['memory_used_gb'])
            stats['mem_used_min'] = np.min(history['memory_used_gb'])
            stats['mem_used_max'] = np.max(history['memory_used_gb'])

        if history['disk_percent']:
            stats['disk_avg'] = np.mean(history['disk_percent'])
            stats['disk_min'] = np.min(history['disk_percent'])
            stats['disk_max'] = np.max(history['disk_percent'])

        if history['network_sent_mbps']:
            stats['net_sent_avg'] = np.mean(history['network_sent_mbps'])
            stats['net_sent_min'] = np.min(history['network_sent_mbps'])
            stats['net_sent_max'] = np.max(history['network_sent_mbps'])

        if history['network_recv_mbps']:
            stats['net_recv_avg'] = np.mean(history['network_recv_mbps'])
            stats['net_recv_min'] = np.min(history['network_recv_mbps'])
            stats['net_recv_max'] = np.max(history['network_recv_mbps'])

        if history['cpu_temp']:
            temps = [t for t in history['cpu_temp'] if t > 0]
            if temps:
                stats['temp_avg'] = np.mean(temps)
                stats['temp_min'] = np.min(temps)
                stats['temp_max'] = np.max(temps)
            else:
                stats['temp_avg'] = 0
                stats['temp_min'] = 0
                stats['temp_max'] = 0

        if history['timestamps']:
            stats['duration'] = history['timestamps'][-1] - history['timestamps'][0]
            stats['data_points'] = len(history['timestamps'])
        else:
            stats['duration'] = 0
            stats['data_points'] = 0

        return stats


def main():
    """메인 함수"""
    app = QApplication(sys.argv)

    # 애플리케이션 스타일 설정
    app.setStyle('Fusion')

    window = SystemMonitorApp()
    window.show()

    sys.exit(app.exec_())


if __name__ == '__main__':
    main()
