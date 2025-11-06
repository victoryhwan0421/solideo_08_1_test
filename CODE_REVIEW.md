# System Resource Monitor - 코드 리뷰 보고서

**작성일**: 2025-11-06
**검토 대상**: System Resource Monitor v1.0.0
**검토 범위**: 전체 코드베이스 (main.py, resource_monitor.py, pdf_generator.py, run.sh)

---

## 목차
1. [보안 문제점](#1-보안-문제점)
2. [성능 문제점](#2-성능-문제점)
3. [코드 품질 문제점](#3-코드-품질-문제점)
4. [에러 처리 문제점](#4-에러-처리-문제점)
5. [아키텍처 문제점](#5-아키텍처-문제점)
6. [의존성 및 환경 문제](#6-의존성-및-환경-문제)
7. [긍정적인 측면](#7-긍정적인-측면)
8. [종합 평가](#8-종합-평가)

---

## 1. 보안 문제점

### 🔴 심각도: 높음

#### 1.1 파일 경로 검증 부재 (main.py:275-285)
```python
file_path, _ = QFileDialog.getSaveFileName(...)
if file_path:
    self.pdf_generator.generate_report(history, stats_summary, file_path)
```

**문제점**:
- 사용자가 제공한 파일 경로에 대한 검증이 전혀 없음
- Path Traversal 공격 가능성 (예: `../../etc/passwd`)
- 시스템 중요 파일 덮어쓰기 가능성
- 파일명에 특수 문자 포함 시 예기치 않은 동작 가능

**영향**:
- 시스템 파일 손상 가능
- 악의적 사용자가 임의의 경로에 파일 쓰기 가능

**권고사항**:
- 파일 경로 정규화 및 검증 추가
- 허용된 디렉토리 내에서만 파일 저장 가능하도록 제한
- 파일명 sanitization 구현

---

#### 1.2 과도하게 넓은 예외 처리 (resource_monitor.py:109, main.py:289)
```python
except Exception:
    return None
```

**문제점**:
- 모든 예외를 무시하고 None 반환
- 실제 보안 문제나 시스템 오류가 숨겨질 수 있음
- 디버깅 불가능
- 에러 로깅 없음

**영향**:
- 공격이나 오류 발생 시 탐지 불가
- 시스템 이상 상태를 인지하지 못함

**권고사항**:
- 구체적인 예외 타입만 catch
- 모든 예외를 로깅
- 중요한 에러는 사용자에게 알림

---

#### 1.3 민감한 시스템 정보 노출
```python
def get_current_stats(self):
    return {
        'cpu_percent': ...,
        'memory_percent': ...,
        'disk_percent': ...,
        'network_sent_mbps': ...,
        'network_recv_mbps': ...,
        ...
    }
```

**문제점**:
- 시스템 리소스 사용 패턴 노출
- 네트워크 트래픽 정보 노출
- PDF 파일에 민감한 정보 저장
- 정보가 암호화되지 않음

**영향**:
- 시스템 사용 패턴 분석을 통한 정보 유출
- 공격자가 시스템 부하 시점 파악 가능
- 내부 네트워크 활동 추적 가능

**권고사항**:
- 민감한 정보 수집 시 사용자 동의 받기
- PDF 파일 암호화 옵션 제공
- 데이터 익명화 옵션 추가

---

#### 1.4 루트 파일시스템 하드코딩 (resource_monitor.py:43, 62)
```python
disk = psutil.disk_usage('/')
```

**문제점**:
- 루트 파티션만 모니터링
- 다른 마운트 포인트 무시
- 잠재적 권한 문제

**영향**:
- Windows에서 오류 발생 가능성
- 멀티 파티션 시스템에서 부정확한 정보

---

#### 1.5 입력 검증 부재 (main.py:24-30)
```python
def __init__(self):
    self.monitor = ResourceMonitor(max_data_points=120)
```

**문제점**:
- `max_data_points` 값에 대한 범위 검증 없음
- 매우 큰 값 전달 시 메모리 고갈 가능성

**영향**:
- DoS 공격 가능성
- 메모리 고갈로 시스템 불안정

---

### 🟡 심각도: 중간

#### 1.6 의존성 버전 범위 과도하게 넓음 (requirements.txt)
```
psutil>=5.9.0
PyQt5>=5.15.0
pyqtgraph>=0.13.0
matplotlib>=3.5.0
numpy>=1.21.0
```

**문제점**:
- 상한 버전 제한 없음
- 미래 버전에서 취약점 포함 가능
- 하위 호환성 깨질 수 있음

**권고사항**:
- 버전 범위 명확히 지정 (예: `psutil>=5.9.0,<6.0.0`)
- 정기적인 보안 업데이트 확인
- Dependabot 또는 Snyk 사용 권장

---

#### 1.7 명령어 주입 가능성 (run.sh:10)
```bash
python_version=$(python3 --version 2>&1)
```

**문제점**:
- 환경 변수 조작 가능성
- PATH 조작을 통한 악의적 python3 실행 가능

**권고사항**:
- 절대 경로 사용
- 환경 변수 검증

---

## 2. 성능 문제점

### 🔴 심각도: 높음

#### 2.1 과도한 업데이트 빈도 (main.py:38)
```python
self.update_timer.start(500)  # 0.5초마다 업데이트
```

**문제점**:
- 0.5초마다 시스템 전체 리소스 스캔
- CPU 사용률 증가 (psutil.cpu_percent에서 0.1초 대기)
- 불필요하게 높은 빈도

**영향**:
- 모니터링 앱 자체가 시스템 부하 유발
- 배터리 소모 증가 (노트북)
- 네트워크 트래픽 증가

**권고사항**:
- 1초 간격으로 변경 고려
- 설정 가능한 업데이트 간격 제공
- 리소스별 업데이트 주기 차별화

---

#### 2.2 불필요한 데이터 복사 (resource_monitor.py:161-173)
```python
def get_history(self):
    return {
        'timestamps': list(self.timestamps),
        'cpu_percent': list(self.cpu_percent),
        ...
    }
```

**문제점**:
- deque를 list로 변환하면서 메모리 복사 발생
- 120개 데이터 포인트 * 9개 메트릭 = 1080개 데이터 복사
- 0.5초마다 호출되면 초당 2160개 복사

**영향**:
- 메모리 사용량 증가
- GC 부하 증가
- 성능 저하

---

#### 2.3 동기적 CPU 사용률 측정 (resource_monitor.py:48)
```python
return psutil.cpu_percent(interval=0.1)
```

**문제점**:
- 0.1초 동안 블로킹
- 메인 스레드에서 실행
- GUI 응답성 저하

**영향**:
- UI 프리징
- 사용자 경험 저하
- 0.5초 업데이트 주기가 실제로는 0.6초 이상 소요

---

#### 2.4 Recording 기능 버그 (main.py:257)
```python
self.recording_data = ResourceMonitor(max_data_points=120)
```

**문제점**:
- 새 인스턴스를 생성하지만 실제로 데이터 수집하지 않음
- `self.monitor`의 데이터를 사용함 (line 269)
- 불필요한 객체 생성

**영향**:
- 메모리 낭비
- 혼란스러운 로직

---

### 🟡 심각도: 중간

#### 2.5 매번 모든 센서 스캔 (resource_monitor.py:100-107)
```python
def get_cpu_temperature(self):
    if hasattr(psutil, "sensors_temperatures"):
        temps = psutil.sensors_temperatures()
        for name, entries in temps.items():
            if entries:
                return entries[0].current
```

**문제점**:
- 매번 모든 온도 센서 스캔
- 첫 번째 센서만 사용하는데 전체 스캔
- 캐싱 없음

**권고사항**:
- 첫 실행 시 센서 식별 후 캐싱
- 특정 센서만 읽기

---

#### 2.6 그래프 렌더링 최적화 부족 (main.py:179-238)
```python
def update_data(self):
    # 모든 그래프를 매번 완전히 다시 그림
    self.cpu_curve.setData(time_axis, history['cpu_percent'])
```

**문제점**:
- 전체 데이터셋을 매번 다시 렌더링
- 증분 업데이트 미사용
- 불필요한 setXRange, setYRange 호출

---

## 3. 코드 품질 문제점

### 🟡 심각도: 중간

#### 3.1 매직 넘버 과다 사용
```python
self.monitor = ResourceMonitor(max_data_points=120)  # 120은 무엇?
self.update_timer.start(500)  # 500은 무엇?
QTimer.singleShot(60000, self.finish_recording)  # 60000은 무엇?
```

**문제점**:
- 숫자의 의미가 불명확
- 유지보수 어려움
- 변경 시 여러 곳 수정 필요

**권고사항**:
```python
UPDATE_INTERVAL_MS = 500
RECORDING_DURATION_MS = 60000
MAX_DATA_POINTS = 120  # 60 seconds * 2 (0.5s interval)
```

---

#### 3.2 하드코딩된 설정값들
```python
self.setGeometry(100, 100, 1400, 900)  # 창 크기
fig = plt.figure(figsize=(11, 8.5))  # PDF 크기
```

**문제점**:
- 화면 해상도에 따라 UI 깨질 수 있음
- 사용자 환경에 맞춤 불가
- 국제 용지 규격 미고려

---

#### 3.3 불완전한 다국어 지원
```python
# 주석은 한글
"""시스템 리소스 모니터링 모듈"""

# UI 텍스트는 영어
self.setWindowTitle('System Resource Monitor')
```

**문제점**:
- 주석과 UI 언어 불일치
- 한글 PDF 지원 불완전 (DejaVu Sans는 한글 미지원)
- 국제화(i18n) 미구현

---

#### 3.4 타입 힌트 부재
```python
def get_cpu_usage(self):
    return psutil.cpu_percent(interval=0.1)

def update(self):
    current_time = time.time()
```

**문제점**:
- 반환 타입 불명확
- IDE 자동완성 제한
- 타입 안전성 부족

**권고사항**:
```python
def get_cpu_usage(self) -> float:
    return psutil.cpu_percent(interval=0.1)

def update(self) -> None:
    current_time: float = time.time()
```

---

#### 3.5 테스트 코드 전무
**문제점**:
- 단위 테스트 없음
- 통합 테스트 없음
- 리팩토링 위험
- 회귀 버그 발견 어려움

---

#### 3.6 문서화 불충분
```python
def create_plot(self, title, x_label, y_label):
    """그래프 위젯 생성"""
```

**문제점**:
- 파라미터 설명 없음
- 반환값 설명 없음
- 사용 예시 없음

---

## 4. 에러 처리 문제점

### 🔴 심각도: 높음

#### 4.1 PDF 생성 실패 시 부분 처리 (main.py:283-290)
```python
if file_path:
    try:
        self.pdf_generator.generate_report(...)
    except Exception as e:
        QMessageBox.critical(self, "Error", f"Failed to generate PDF:\n{str(e)}")
```

**문제점**:
- 실패 시 상태 복구 없음
- 부분적으로 생성된 파일 남을 수 있음
- 에러 로깅 없음
- 사용자에게 복구 방법 안내 없음

---

#### 4.2 디스크 용량 확인 부재
```python
self.pdf_generator.generate_report(history, stats_summary, file_path)
```

**문제점**:
- PDF 생성 전 디스크 공간 확인 안 함
- 생성 중 디스크 풀 발생 가능
- 불완전한 파일 생성

---

#### 4.3 네트워크 카운터 오버플로우 미처리 (resource_monitor.py:85-86)
```python
sent_speed = (current_net_io.bytes_sent - self.prev_net_io.bytes_sent) / time_delta
recv_speed = (current_net_io.bytes_recv - self.prev_net_io.bytes_recv) / time_delta
```

**문제점**:
- 카운터가 롤오버(wrap around)되면 음수값 발생
- 시스템 재시작 시 처리 안 됨
- 네트워크 인터페이스 변경 시 오류

---

#### 4.4 타이머 정리 누락
```python
def __init__(self):
    self.update_timer = QTimer()
    self.update_timer.start(500)
```

**문제점**:
- 애플리케이션 종료 시 타이머 정리 안 됨
- closeEvent 오버라이드 없음
- 리소스 누수 가능성

---

### 🟡 심각도: 중간

#### 4.5 온도 센서 예외 무시 (resource_monitor.py:109)
```python
except Exception:
    return None
```

**문제점**:
- PermissionError, OSError 등 구분 안 함
- 사용자에게 권한 필요 알림 불가
- 시스템별 센서 차이 무시

---

## 5. 아키텍처 문제점

### 🟡 심각도: 중간

#### 5.1 단일 책임 원칙 위반 (main.py)
```python
class SystemMonitorApp(QMainWindow):
    # UI 관리
    # 데이터 수집 관리
    # PDF 생성 관리
    # 통계 계산
```

**문제점**:
- 한 클래스가 너무 많은 책임
- 테스트 어려움
- 재사용 불가

**권고사항**:
- UI와 비즈니스 로직 분리
- Controller 계층 추가
- MVVM 또는 MVP 패턴 적용

---

#### 5.2 의존성 주입 부재
```python
def __init__(self):
    self.monitor = ResourceMonitor(max_data_points=120)
    self.pdf_generator = PDFGenerator()
```

**문제점**:
- 하드코딩된 의존성
- 테스트 시 Mock 객체 주입 불가
- 유연성 부족

---

#### 5.3 설정 관리 부재
**문제점**:
- 사용자 설정 저장 기능 없음
- 창 크기, 위치 저장 안 됨
- 업데이트 간격 설정 불가
- 모니터링 대상 선택 불가

**권고사항**:
- QSettings 사용
- 설정 파일 구현 (JSON, YAML)
- 환경 변수 지원

---

#### 5.4 로깅 시스템 부재
**문제점**:
- print 문 없음
- 디버그 로그 없음
- 에러 추적 불가
- 사용자 행동 기록 없음

**권고사항**:
- Python logging 모듈 사용
- 로그 레벨 구분 (DEBUG, INFO, WARNING, ERROR)
- 로그 파일 저장

---

#### 5.5 확장성 부족
**문제점**:
- 새로운 메트릭 추가 어려움
- 플러그인 시스템 없음
- 커스텀 그래프 추가 불가

---

## 6. 의존성 및 환경 문제

### 🟡 심각도: 중간

#### 6.1 플랫폼 종속성 (run.sh)
```bash
#!/bin/bash
python3 main.py
```

**문제점**:
- Windows에서 실행 불가
- 크로스 플랫폼 지원 미흡

**권고사항**:
- Python 진입점 사용 (setup.py)
- Console script 정의
- .bat 파일 추가 제공

---

#### 6.2 Python 버전 명시 부재 (requirements.txt)
**문제점**:
- Python 최소 버전 명시 안 됨
- Python 2/3 호환성 불명확

**권고사항**:
```python
# pyproject.toml
[project]
requires-python = ">=3.7"
```

---

#### 6.3 가상환경 가이드 부재
**문제점**:
- README에 venv 사용법 없음
- 시스템 Python 오염 가능성

---

## 7. 긍정적인 측면

### ✅ 잘된 부분

1. **명확한 모듈 분리**
   - resource_monitor, pdf_generator, main 분리
   - 각 모듈의 역할이 명확함

2. **효율적인 데이터 구조**
   - deque 사용으로 메모리 관리 효율적
   - maxlen으로 자동 크기 제한

3. **직관적인 UI**
   - pyqtgraph를 사용한 실시간 그래프
   - 명확한 통계 표시

4. **좋은 PDF 구조**
   - 3페이지로 체계적 구성
   - 그래프와 테이블 조합

5. **의존성 확인 스크립트**
   - run.sh의 사전 검증 로직

---

## 8. 종합 평가

### 보안 점수: 4/10
- **주요 이슈**: 파일 경로 검증 부재, 과도한 예외 처리, 시스템 정보 노출
- **위험도**: 높음
- **즉시 조치 필요 항목**: 파일 경로 검증, 예외 처리 개선

### 성능 점수: 5/10
- **주요 이슈**: 과도한 업데이트 빈도, 불필요한 데이터 복사
- **위험도**: 중간
- **권장 조치**: 업데이트 간격 조정, 데이터 복사 최소화

### 코드 품질 점수: 6/10
- **주요 이슈**: 매직 넘버, 타입 힌트 부재, 테스트 없음
- **위험도**: 중간
- **권장 조치**: 리팩토링, 테스트 추가

### 유지보수성 점수: 5/10
- **주요 이슈**: 단일 책임 원칙 위반, 로깅 부재
- **위험도**: 중간
- **권장 조치**: 아키텍처 개선, 로깅 추가

### 전체 평가: C+ (평균 5/10)

---

## 우선순위별 개선 권장사항

### 🔴 즉시 조치 필요 (1주 이내)
1. **파일 경로 검증 추가** (main.py:275)
2. **구체적인 예외 처리** (전체)
3. **네트워크 카운터 오버플로우 처리** (resource_monitor.py:85)
4. **디스크 공간 확인 추가** (main.py:283)

### 🟡 단기 개선 (1개월 이내)
5. **업데이트 간격 조정 및 설정 가능화** (main.py:38)
6. **로깅 시스템 구축**
7. **타입 힌트 추가**
8. **매직 넘버 상수화**
9. **의존성 버전 범위 명확화** (requirements.txt)

### 🟢 중장기 개선 (3개월 이내)
10. **아키텍처 리팩토링** (MVVM/MVP 패턴)
11. **단위 테스트 작성**
12. **설정 관리 시스템 구축**
13. **국제화(i18n) 지원**
14. **크로스 플랫폼 지원 개선**

---

## 결론

이 프로젝트는 **기본적인 기능은 잘 작동하지만, 프로덕션 환경에서 사용하기에는 보안 및 안정성 문제**가 있습니다.

**현재 상태**: 프로토타입/개인 프로젝트 수준
**프로덕션 준비도**: 30%
**권장 조치**: 보안 이슈 해결 후 코드 품질 개선

---

**리뷰어**: AI Code Reviewer
**리뷰 일자**: 2025-11-06
**리뷰 버전**: v1.0
