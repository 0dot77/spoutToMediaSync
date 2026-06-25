MediaSync Spout 미디어 송출 테스트

이 도구는 지정된 폴더의 영상 또는 이미지를 읽어 MediaSync에서 받을 수 있는 Spout 소스로 송출합니다.
기본 출력 해상도는 4320x1200입니다.


지원 파일

영상:
- .mp4
- .mov
- .webm
- .mkv
- .avi
- .m4v
- .wmv

이미지:
- .jpg
- .jpeg
- .png
- .bmp
- .tif
- .tiff
- .webp

이미지는 기본적으로 30fps로 10초 동안 반복 송출되고, loop가 켜져 있으면 다시 같은 파일을 송출합니다.
시간과 FPS는 config의 image_duration_seconds, image_fps 값으로 조정할 수 있습니다.


좌/우 현장별 송출

구성:
- sender_left.json: 왼쪽 현장 Spout 설정
- sender_right.json: 오른쪽 현장 Spout 설정
- videos\left: 왼쪽 현장 소스 폴더
- videos\right: 오른쪽 현장 소스 폴더
- run_sender_left.bat / run_sender_right.bat: sender만 실행
- start_left.bat / start_right.bat: sender 실행 후 MediaSync 실행

사용 방법:
1. 이 폴더 전체를 현장 PC에 복사합니다.
2. 왼쪽 PC는 videos\left에 영상 또는 이미지 파일을 넣고 start_left.bat를 실행합니다.
3. 오른쪽 PC는 videos\right에 영상 또는 이미지 파일을 넣고 start_right.bat를 실행합니다.
4. MediaSync에서 해당 Spout sender 이름을 매핑합니다.

Spout sender 이름:
- 왼쪽: JejuToon_Dance_Left
- 오른쪽: JejuToon_Dance_Right


단일 송출

1. 프로젝트 루트 폴더에 영상 또는 이미지 파일을 넣습니다.
2. run_sender.bat 또는 start_sender_and_mediasync.bat를 실행합니다.
3. 기본 config는 sender_config.json입니다.


주요 설정

- sender_name: MediaSync에서 보이는 Spout 소스 이름
- target_width / target_height: 송출 해상도
- scale_mode: stretch, contain, cover
- video_folder: 감시할 소스 폴더. 하위 호환을 위해 이름은 video_folder로 유지합니다.
- file_extensions: 인식할 영상/이미지 확장자
- image_extensions: 이미지로 처리할 확장자
- image_duration_seconds: 이미지 1장 송출 시간
- image_fps: 이미지 송출 FPS
- loop: 파일 목록 반복 재생 여부


scale_mode

- stretch: 원본 비율과 관계없이 target 해상도에 꽉 채웁니다.
- contain: 원본 비율을 유지하고 남는 영역은 검정으로 둡니다.
- cover: 원본 비율을 유지하면서 화면을 채우고 넘치는 영역을 중앙 기준으로 자릅니다.


설치

필요 패키지가 없는 PC에서는 install_requirements.bat를 먼저 실행합니다.
requirements.txt에는 SpoutGL, PyOpenGL, glfw, opencv-python, numpy가 포함되어 있습니다.


송출 테스트

영상 또는 이미지 없이 Spout 송출만 확인하려면 다음을 실행합니다.

python spout_video_sender.py --config sender_left.json --self-test
python spout_video_sender.py --config sender_right.json --self-test


종료

sender 콘솔 창에서 Ctrl+C를 누릅니다.
