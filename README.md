# 3D Motion Data Post-Processing

AI & Machine Learning Assignment 02. BlazePose 3D 모션 데이터의 문제를 찾고 후처리로 개선합니다.

## 파일

| 파일 | 내용 |
|---|---|
| `scripts/p1_create_raw_keypoints.py` | 영상에서 3D 키포인트 추출 (수업 제공) |
| `scripts/p1_2_post_processing_original.py` | 수업 제공 후처리, 수정 전 |
| `scripts/p1_2_post_processing.py` | 제공 후처리 + 추가 후처리 실행 |
| `scripts/p1_2_enhanced.py` | 추가 후처리 구현 |
| `scripts/evaluate_motion.py` | 전후 비교 지표 |
| `scripts/make_report_figures.py` | 보고서 그림과 비교 영상 (원본 영상 필요) |
| `unity/BlazeBatchRender.cs` | Unity 캐릭터 렌더링 (수업 Unity 프로젝트 필요) |
| `utils/viser_test.py` | Viser 시각화 (수업 제공) |

## 실행

```bash
python scripts/p1_2_post_processing.py          # data/processed 에 결과 저장
python scripts/p1_2_post_processing.py --viser  # 왼쪽 제공 방법, 오른쪽 추가 방법 (http://localhost:8080)
```

## 추가한 후처리

1. 이상치 제거: Hampel 필터 (11프레임, 3×MAD)
2. 스무딩: Gaussian 필터 (σ=2프레임)
3. 뼈 길이 고정: 좌우 공통 중앙값
4. 지면 보정: 발끝과 발뒤꿈치 최저점을 스무딩한 뒤 빼기

## 결과 (1,327프레임)

| 지표 | raw | 제공 방법 | 추가 방법 |
|---|---|---|---|
| 전신 떨림 (2차 차분 평균, cm) | 6.03 | 6.23 | 1.14 |
| 골반 높이 떨림 (2차 차분 평균, cm) | 0.01 | 1.07 | 0.12 |
| 손목 25cm/프레임 초과 (회) | 153 | 153 | 10 |
| 뼈 길이 변동계수 (%) | 13.17 | 13.17 | 0.00 (길이를 고정한 결과) |
| 최저 발 높이와 지면의 평균 차이 (cm) | 76.53 | 0.00 | 0.33 |

![wrist](data/output/fig3_wrist.png)
![pelvis](data/output/fig4_pelvis.png)
![strip](data/output/fig5_strip.png)

한계: 손목 움직임 폭이 8% 줄고, 발이 지면 아래로 최대 1.56cm 들어갑니다. 정답 데이터가 없어 실제 정확도는 검증하지 못했습니다.

원본 영상은 저작권 때문에 포함하지 않았습니다.
