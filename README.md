# System Resource Monitor

실시간 시스템 리소스 모니터링 애플리케이션

## 개요

시스템 리소스 실시간 모니터링 시스템은 컴퓨터의 다양한 하드웨어 리소스를 실시간으로 추적하고 시각화하는 데스크톱 애플리케이션입니다.

## 주요 기능

### 실시간 모니터링
- **CPU 사용률**: CPU 사용률을 실시간으로 추적
- **메모리 사용률**: RAM 사용률 및 사용량(GB) 추적
- **디스크 사용률**: 디스크 사용률 및 사용량(GB) 추적
- **네트워크 트래픽**: 업로드/다운로드 속도(Mbps) 추적
- **CPU 온도**: CPU 온도 모니터링 (지원되는 시스템에서)

### 실시간 시각화
- 모든 리소스를 실시간 그래프로 표시
- 0.5초마다 자동 갱신
- X축 시간은 최대 60초까지 표시
- 직관적인 컬러 코딩 및 범례

### PDF 보고서 생성
- "Start 1-Minute Recording" 버튼으로 1분간 데이터 수집
- 기록 중 남은 시간 실시간 표시
- 수집된 데이터를 PDF 보고서로 자동 생성
- 사용자가 저장 경로 직접 지정 가능
- "Recording Completed!" 안내창 표시

### PDF 보고서 내용
- **페이지 1**: CPU 및 메모리 그래프 (평균선 포함)
- **페이지 2**: 디스크 및 네트워크 그래프 (평균선 포함)
- **페이지 3**: 통계 요약 테이블 (평균, 최소, 최대값)

## 시스템 요구사항

- Python 3.7 이상
- Linux, Windows, macOS (PyQt5 지원 플랫폼)

## 설치 방법

### 1. 저장소 클론

```bash
git clone <repository-url>
cd solideo_08_1_test
```

### 2. 의존성 설치

```bash
pip install -r requirements.txt
```

또는 개별 설치:

```bash
pip install psutil PyQt5 pyqtgraph matplotlib numpy
```

## 실행 방법

```bash
python main.py
```

## 사용 방법

### 실시간 모니터링

1. 애플리케이션을 실행하면 자동으로 모니터링 시작
2. 상단에 현재 통계가 표 형태로 표시됨
3. 중앙에 6개의 실시간 그래프가 표시됨:
   - CPU 사용률
   - 메모리 사용률
   - 디스크 사용률
   - 네트워크 속도 (업로드/다운로드)
   - CPU 온도
4. 모든 그래프는 0.5초마다 자동 갱신

### PDF 보고서 생성

1. "Start 1-Minute Recording" 버튼 클릭
2. 1분 동안 자동으로 데이터 수집
3. 남은 시간이 화면에 표시됨
4. 1분 후 파일 저장 대화상자 자동 표시
5. 저장 경로 및 파일명 지정
6. "Recording Completed!" 메시지 확인

## 파일 구조

```
solideo_08_1_test/
├── main.py                 # 메인 애플리케이션 (GUI)
├── resource_monitor.py     # 시스템 리소스 모니터링 백엔드
├── pdf_generator.py        # PDF 보고서 생성
├── requirements.txt        # Python 의존성
└── README.md              # 프로젝트 문서
```

## 기술 스택

- **GUI Framework**: PyQt5
- **그래프 시각화**: pyqtgraph
- **시스템 모니터링**: psutil
- **PDF 생성**: matplotlib
- **데이터 처리**: numpy

## 주요 클래스 및 모듈

### resource_monitor.py

- `ResourceMonitor`: 시스템 리소스 모니터링 클래스
  - `update()`: 모든 리소스 데이터 업데이트
  - `get_current_stats()`: 현재 통계 반환
  - `get_history()`: 전체 히스토리 반환

### pdf_generator.py

- `PDFGenerator`: PDF 보고서 생성 클래스
  - `generate_report()`: 3페이지 PDF 보고서 생성

### main.py

- `SystemMonitorApp`: 메인 애플리케이션 클래스
  - `init_ui()`: UI 초기화
  - `update_data()`: 0.5초마다 데이터 및 UI 업데이트
  - `start_recording()`: 1분 기록 시작
  - `finish_recording()`: 기록 완료 및 PDF 생성

## 모니터링 지표

| 지표 | 단위 | 설명 |
|------|------|------|
| CPU Usage | % | 전체 CPU 사용률 |
| Memory Usage | % / GB | 메모리 사용률 및 사용량 |
| Disk Usage | % / GB | 디스크 사용률 및 사용량 |
| Network Upload | Mbps | 네트워크 업로드 속도 |
| Network Download | Mbps | 네트워크 다운로드 속도 |
| CPU Temperature | °C | CPU 온도 (지원되는 경우) |

## 트러블슈팅

### CPU 온도가 표시되지 않는 경우

- CPU 온도 센서가 지원되지 않는 시스템일 수 있습니다
- Linux: `lm-sensors` 패키지 설치 필요할 수 있음
- Windows/macOS: 일부 시스템에서 지원되지 않을 수 있음

### PyQt5 설치 오류

```bash
# Ubuntu/Debian
sudo apt-get install python3-pyqt5

# macOS
brew install pyqt5
```

## 라이선스

이 프로젝트는 MIT 라이선스 하에 배포됩니다.

## 기여

버그 리포트 및 기능 제안은 이슈 트래커를 통해 제출해 주세요.

## 작성자

System Monitor Development Team

## 버전

v1.0.0 - 초기 릴리스
