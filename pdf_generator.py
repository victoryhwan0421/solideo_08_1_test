"""
PDF 생성 모듈
시스템 리소스 모니터링 데이터를 PDF 보고서로 생성합니다.
"""

import matplotlib
matplotlib.use('Agg')  # GUI 없는 백엔드 사용
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import numpy as np
from datetime import datetime


class PDFGenerator:
    """PDF 보고서 생성 클래스"""

    def __init__(self):
        # 한글 폰트 설정 (Linux에서 사용 가능한 폰트)
        plt.rcParams['font.family'] = 'DejaVu Sans'
        plt.rcParams['axes.unicode_minus'] = False

    def generate_report(self, history_data, stats_summary, output_path):
        """
        시스템 리소스 모니터링 보고서 생성

        Args:
            history_data: 히스토리 데이터 딕셔너리
            stats_summary: 통계 요약 딕셔너리
            output_path: PDF 파일 저장 경로
        """
        with PdfPages(output_path) as pdf:
            # 페이지 1: CPU 및 메모리
            self._create_page_1(history_data, stats_summary, pdf)

            # 페이지 2: 디스크 및 네트워크
            self._create_page_2(history_data, stats_summary, pdf)

            # 페이지 3: 통계 요약 테이블
            self._create_page_3(stats_summary, pdf)

            # 메타데이터 추가
            d = pdf.infodict()
            d['Title'] = 'System Resource Monitor Report'
            d['Author'] = 'System Monitor'
            d['Subject'] = 'System Resource Monitoring'
            d['Keywords'] = 'CPU Memory Disk Network Monitor'
            d['CreationDate'] = datetime.now()

    def _create_page_1(self, history_data, stats_summary, pdf):
        """페이지 1: CPU 및 메모리 그래프"""
        fig = plt.figure(figsize=(11, 8.5))
        fig.suptitle('System Resource Monitor Report - CPU & Memory',
                     fontsize=16, fontweight='bold')

        # 시간 축 생성 (상대 시간)
        timestamps = history_data['timestamps']
        if not timestamps:
            return

        start_time = timestamps[0]
        time_axis = [(t - start_time) for t in timestamps]

        # 1. CPU 사용률
        ax1 = plt.subplot(3, 1, 1)
        cpu_data = history_data['cpu_percent']
        ax1.plot(time_axis, cpu_data, 'b-', linewidth=2, label='CPU Usage')
        ax1.fill_between(time_axis, cpu_data, alpha=0.3)
        ax1.set_ylabel('CPU Usage (%)', fontsize=11, fontweight='bold')
        ax1.set_title('CPU Usage Over Time', fontsize=12, fontweight='bold')
        ax1.grid(True, alpha=0.3)
        ax1.set_ylim(0, 100)
        ax1.legend(loc='upper right')

        # 평균선 추가
        if cpu_data:
            avg_cpu = np.mean(cpu_data)
            ax1.axhline(y=avg_cpu, color='r', linestyle='--',
                       label=f'Avg: {avg_cpu:.1f}%')
            ax1.legend(loc='upper right')

        # 2. 메모리 사용률
        ax2 = plt.subplot(3, 1, 2)
        mem_data = history_data['memory_percent']
        ax2.plot(time_axis, mem_data, 'g-', linewidth=2, label='Memory Usage')
        ax2.fill_between(time_axis, mem_data, alpha=0.3, color='green')
        ax2.set_ylabel('Memory Usage (%)', fontsize=11, fontweight='bold')
        ax2.set_title('Memory Usage Over Time', fontsize=12, fontweight='bold')
        ax2.grid(True, alpha=0.3)
        ax2.set_ylim(0, 100)
        ax2.legend(loc='upper right')

        # 평균선 추가
        if mem_data:
            avg_mem = np.mean(mem_data)
            ax2.axhline(y=avg_mem, color='r', linestyle='--',
                       label=f'Avg: {avg_mem:.1f}%')
            ax2.legend(loc='upper right')

        # 3. CPU 온도
        ax3 = plt.subplot(3, 1, 3)
        temp_data = history_data['cpu_temp']
        ax3.plot(time_axis, temp_data, 'r-', linewidth=2, label='CPU Temperature')
        ax3.fill_between(time_axis, temp_data, alpha=0.3, color='red')
        ax3.set_xlabel('Time (seconds)', fontsize=11, fontweight='bold')
        ax3.set_ylabel('Temperature (C)', fontsize=11, fontweight='bold')
        ax3.set_title('CPU Temperature Over Time', fontsize=12, fontweight='bold')
        ax3.grid(True, alpha=0.3)
        ax3.legend(loc='upper right')

        # 평균선 추가
        if temp_data and max(temp_data) > 0:
            avg_temp = np.mean([t for t in temp_data if t > 0])
            if avg_temp > 0:
                ax3.axhline(y=avg_temp, color='orange', linestyle='--',
                           label=f'Avg: {avg_temp:.1f}C')
                ax3.legend(loc='upper right')

        plt.tight_layout()
        pdf.savefig(fig)
        plt.close()

    def _create_page_2(self, history_data, stats_summary, pdf):
        """페이지 2: 디스크 및 네트워크 그래프"""
        fig = plt.figure(figsize=(11, 8.5))
        fig.suptitle('System Resource Monitor Report - Disk & Network',
                     fontsize=16, fontweight='bold')

        # 시간 축 생성
        timestamps = history_data['timestamps']
        if not timestamps:
            return

        start_time = timestamps[0]
        time_axis = [(t - start_time) for t in timestamps]

        # 1. 디스크 사용률
        ax1 = plt.subplot(3, 1, 1)
        disk_data = history_data['disk_percent']
        ax1.plot(time_axis, disk_data, 'm-', linewidth=2, label='Disk Usage')
        ax1.fill_between(time_axis, disk_data, alpha=0.3, color='magenta')
        ax1.set_ylabel('Disk Usage (%)', fontsize=11, fontweight='bold')
        ax1.set_title('Disk Usage Over Time', fontsize=12, fontweight='bold')
        ax1.grid(True, alpha=0.3)
        ax1.set_ylim(0, 100)
        ax1.legend(loc='upper right')

        # 2. 네트워크 송신
        ax2 = plt.subplot(3, 1, 2)
        sent_data = history_data['network_sent_mbps']
        ax2.plot(time_axis, sent_data, 'c-', linewidth=2, label='Upload Speed')
        ax2.fill_between(time_axis, sent_data, alpha=0.3, color='cyan')
        ax2.set_ylabel('Upload Speed (Mbps)', fontsize=11, fontweight='bold')
        ax2.set_title('Network Upload Speed Over Time', fontsize=12, fontweight='bold')
        ax2.grid(True, alpha=0.3)
        ax2.legend(loc='upper right')

        # 평균선 추가
        if sent_data:
            avg_sent = np.mean(sent_data)
            ax2.axhline(y=avg_sent, color='r', linestyle='--',
                       label=f'Avg: {avg_sent:.2f} Mbps')
            ax2.legend(loc='upper right')

        # 3. 네트워크 수신
        ax3 = plt.subplot(3, 1, 3)
        recv_data = history_data['network_recv_mbps']
        ax3.plot(time_axis, recv_data, 'y-', linewidth=2, label='Download Speed')
        ax3.fill_between(time_axis, recv_data, alpha=0.3, color='yellow')
        ax3.set_xlabel('Time (seconds)', fontsize=11, fontweight='bold')
        ax3.set_ylabel('Download Speed (Mbps)', fontsize=11, fontweight='bold')
        ax3.set_title('Network Download Speed Over Time', fontsize=12, fontweight='bold')
        ax3.grid(True, alpha=0.3)
        ax3.legend(loc='upper right')

        # 평균선 추가
        if recv_data:
            avg_recv = np.mean(recv_data)
            ax3.axhline(y=avg_recv, color='r', linestyle='--',
                       label=f'Avg: {avg_recv:.2f} Mbps')
            ax3.legend(loc='upper right')

        plt.tight_layout()
        pdf.savefig(fig)
        plt.close()

    def _create_page_3(self, stats_summary, pdf):
        """페이지 3: 통계 요약 테이블"""
        fig = plt.figure(figsize=(11, 8.5))
        fig.suptitle('System Resource Monitor Report - Statistics Summary',
                     fontsize=16, fontweight='bold')

        ax = plt.subplot(1, 1, 1)
        ax.axis('tight')
        ax.axis('off')

        # 테이블 데이터 준비
        table_data = [
            ['Metric', 'Average', 'Minimum', 'Maximum'],
            ['CPU Usage (%)',
             f"{stats_summary.get('cpu_avg', 0):.2f}",
             f"{stats_summary.get('cpu_min', 0):.2f}",
             f"{stats_summary.get('cpu_max', 0):.2f}"],
            ['Memory Usage (%)',
             f"{stats_summary.get('mem_avg', 0):.2f}",
             f"{stats_summary.get('mem_min', 0):.2f}",
             f"{stats_summary.get('mem_max', 0):.2f}"],
            ['Memory Used (GB)',
             f"{stats_summary.get('mem_used_avg', 0):.2f}",
             f"{stats_summary.get('mem_used_min', 0):.2f}",
             f"{stats_summary.get('mem_used_max', 0):.2f}"],
            ['Disk Usage (%)',
             f"{stats_summary.get('disk_avg', 0):.2f}",
             f"{stats_summary.get('disk_min', 0):.2f}",
             f"{stats_summary.get('disk_max', 0):.2f}"],
            ['Upload Speed (Mbps)',
             f"{stats_summary.get('net_sent_avg', 0):.2f}",
             f"{stats_summary.get('net_sent_min', 0):.2f}",
             f"{stats_summary.get('net_sent_max', 0):.2f}"],
            ['Download Speed (Mbps)',
             f"{stats_summary.get('net_recv_avg', 0):.2f}",
             f"{stats_summary.get('net_recv_min', 0):.2f}",
             f"{stats_summary.get('net_recv_max', 0):.2f}"],
            ['CPU Temperature (C)',
             f"{stats_summary.get('temp_avg', 0):.2f}",
             f"{stats_summary.get('temp_min', 0):.2f}",
             f"{stats_summary.get('temp_max', 0):.2f}"],
        ]

        # 테이블 생성
        table = ax.table(cellText=table_data, cellLoc='center', loc='center',
                        colWidths=[0.3, 0.2, 0.2, 0.2])
        table.auto_set_font_size(False)
        table.set_fontsize(11)
        table.scale(1, 2.5)

        # 헤더 스타일링
        for i in range(4):
            cell = table[(0, i)]
            cell.set_facecolor('#4CAF50')
            cell.set_text_props(weight='bold', color='white')

        # 교대로 색상 적용
        for i in range(1, len(table_data)):
            for j in range(4):
                cell = table[(i, j)]
                if i % 2 == 0:
                    cell.set_facecolor('#f0f0f0')

        # 추가 정보
        info_text = f"\nReport Generation Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        info_text += f"Monitoring Duration: {stats_summary.get('duration', 0):.1f} seconds\n"
        info_text += f"Total Data Points: {stats_summary.get('data_points', 0)}\n"

        plt.text(0.5, 0.15, info_text, ha='center', va='top',
                fontsize=11, transform=ax.transAxes,
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

        plt.tight_layout()
        pdf.savefig(fig)
        plt.close()
