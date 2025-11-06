"""
시스템 리소스 모니터링 모듈
CPU, 메모리, 디스크, 네트워크, 온도 등을 추적합니다.
"""

import psutil
import time
from datetime import datetime
from collections import deque


class ResourceMonitor:
    """시스템 리소스를 모니터링하는 클래스"""

    def __init__(self, max_data_points=120):
        """
        Args:
            max_data_points: 저장할 최대 데이터 포인트 수 (60초 * 2 = 120)
        """
        self.max_data_points = max_data_points

        # 데이터 저장용 deque (자동으로 오래된 데이터 제거)
        self.timestamps = deque(maxlen=max_data_points)
        self.cpu_percent = deque(maxlen=max_data_points)
        self.memory_percent = deque(maxlen=max_data_points)
        self.memory_used_gb = deque(maxlen=max_data_points)
        self.memory_total_gb = 0
        self.disk_percent = deque(maxlen=max_data_points)
        self.disk_used_gb = deque(maxlen=max_data_points)
        self.disk_total_gb = 0
        self.network_sent_mbps = deque(maxlen=max_data_points)
        self.network_recv_mbps = deque(maxlen=max_data_points)
        self.cpu_temp = deque(maxlen=max_data_points)

        # 네트워크 속도 계산을 위한 이전 값
        self.prev_net_io = None
        self.prev_net_time = None

        # 초기 메모리 및 디스크 총량 설정
        mem = psutil.virtual_memory()
        self.memory_total_gb = mem.total / (1024**3)

        disk = psutil.disk_usage('/')
        self.disk_total_gb = disk.total / (1024**3)

    def get_cpu_usage(self):
        """CPU 사용률 반환 (%)"""
        return psutil.cpu_percent(interval=0.1)

    def get_memory_usage(self):
        """메모리 사용률 및 사용량 반환"""
        mem = psutil.virtual_memory()
        return {
            'percent': mem.percent,
            'used_gb': mem.used / (1024**3),
            'total_gb': mem.total / (1024**3),
            'available_gb': mem.available / (1024**3)
        }

    def get_disk_usage(self):
        """디스크 사용률 및 사용량 반환"""
        disk = psutil.disk_usage('/')
        return {
            'percent': disk.percent,
            'used_gb': disk.used / (1024**3),
            'total_gb': disk.total / (1024**3),
            'free_gb': disk.free / (1024**3)
        }

    def get_network_speed(self):
        """네트워크 송수신 속도 반환 (Mbps)"""
        current_net_io = psutil.net_io_counters()
        current_time = time.time()

        if self.prev_net_io is None:
            self.prev_net_io = current_net_io
            self.prev_net_time = current_time
            return {'sent_mbps': 0, 'recv_mbps': 0}

        time_delta = current_time - self.prev_net_time
        if time_delta == 0:
            return {'sent_mbps': 0, 'recv_mbps': 0}

        # bytes per second를 Mbps로 변환
        sent_speed = (current_net_io.bytes_sent - self.prev_net_io.bytes_sent) / time_delta
        recv_speed = (current_net_io.bytes_recv - self.prev_net_io.bytes_recv) / time_delta

        sent_mbps = (sent_speed * 8) / (1024 * 1024)  # bytes/s to Mbps
        recv_mbps = (recv_speed * 8) / (1024 * 1024)

        self.prev_net_io = current_net_io
        self.prev_net_time = current_time

        return {'sent_mbps': sent_mbps, 'recv_mbps': recv_mbps}

    def get_cpu_temperature(self):
        """CPU 온도 반환 (°C)"""
        try:
            # Linux의 경우
            if hasattr(psutil, "sensors_temperatures"):
                temps = psutil.sensors_temperatures()
                if temps:
                    # 가능한 센서들 확인
                    for name, entries in temps.items():
                        if entries:
                            # 첫 번째 온도 센서 사용
                            return entries[0].current
            return None
        except Exception:
            return None

    def update(self):
        """모든 리소스 데이터 업데이트"""
        current_time = time.time()

        # CPU
        cpu = self.get_cpu_usage()
        self.cpu_percent.append(cpu)

        # 메모리
        mem = self.get_memory_usage()
        self.memory_percent.append(mem['percent'])
        self.memory_used_gb.append(mem['used_gb'])

        # 디스크
        disk = self.get_disk_usage()
        self.disk_percent.append(disk['percent'])
        self.disk_used_gb.append(disk['used_gb'])

        # 네트워크
        net = self.get_network_speed()
        self.network_sent_mbps.append(net['sent_mbps'])
        self.network_recv_mbps.append(net['recv_mbps'])

        # CPU 온도
        temp = self.get_cpu_temperature()
        self.cpu_temp.append(temp if temp is not None else 0)

        # 타임스탬프
        self.timestamps.append(current_time)

    def get_current_stats(self):
        """현재 통계 반환"""
        if not self.cpu_percent:
            return None

        return {
            'cpu_percent': self.cpu_percent[-1],
            'memory_percent': self.memory_percent[-1],
            'memory_used_gb': self.memory_used_gb[-1],
            'memory_total_gb': self.memory_total_gb,
            'disk_percent': self.disk_percent[-1],
            'disk_used_gb': self.disk_used_gb[-1],
            'disk_total_gb': self.disk_total_gb,
            'network_sent_mbps': self.network_sent_mbps[-1],
            'network_recv_mbps': self.network_recv_mbps[-1],
            'cpu_temp': self.cpu_temp[-1],
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }

    def get_history(self):
        """전체 히스토리 반환"""
        return {
            'timestamps': list(self.timestamps),
            'cpu_percent': list(self.cpu_percent),
            'memory_percent': list(self.memory_percent),
            'memory_used_gb': list(self.memory_used_gb),
            'disk_percent': list(self.disk_percent),
            'disk_used_gb': list(self.disk_used_gb),
            'network_sent_mbps': list(self.network_sent_mbps),
            'network_recv_mbps': list(self.network_recv_mbps),
            'cpu_temp': list(self.cpu_temp)
        }

    def clear(self):
        """모든 데이터 초기화"""
        self.timestamps.clear()
        self.cpu_percent.clear()
        self.memory_percent.clear()
        self.memory_used_gb.clear()
        self.disk_percent.clear()
        self.disk_used_gb.clear()
        self.network_sent_mbps.clear()
        self.network_recv_mbps.clear()
        self.cpu_temp.clear()
        self.prev_net_io = None
        self.prev_net_time = None
