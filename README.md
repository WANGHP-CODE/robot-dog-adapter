# Robot Dog Adapter

智身科技（钢镚 / 铜锤）四足机器人接入 [UAV-Inspection-Platform](https://github.com/WANGHP-CODE/UAV-Inspection-Platform) 的适配层。

## 支持功能

- [x] RTSP 视频流拉取与测试（前置 / 后置摄像头）
- [ ] ROS2 传感器数据订阅（激光雷达、IMU、超声波）
- [ ] 运动控制指令下发
- [ ] 巡检任务编排

## 机器狗默认连接信息

### RTSP 视频流

| 连接方式 | 前置摄像头 | 后置摄像头 |
|---|---|---|
| WiFi | `rtsp://192.168.234.1:8554/front` | `rtsp://192.168.234.1:8554/back` |
| G20 | `rtsp://192.168.144.144:8554/front` | `rtsp://192.168.144.144:8554/back` |
| 网口 | `rtsp://192.168.168.168:8554/front` | `rtsp://192.168.168.168:8554/back` |

### SSH / ROS2

```bash
# 登录算力板
ssh jszr@192.168.168.100

# 查看版本
cat /opt/release/version.yaml

# 查看运行中的 ROS2 节点
robot-launch list
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 测试前置摄像头 RTSP 流

```bash
python scripts/test_front_camera.py
```

或运行通用测试工具：

```bash
python -m src.video_tester --url rtsp://192.168.168.168:8554/front --show --save-frames
```

## 项目结构

```
robot-dog-adapter/
├── config/                 # 配置文件
│   └── robot_dog.yaml      # 机器狗默认地址配置
├── src/                    # 源码
│   ├── rtsp_client.py      # RTSP 拉流客户端
│   ├── video_tester.py     # 视频测试入口
│   └── utils/              # 工具模块
├── scripts/                # 常用脚本
│   └── test_front_camera.py
├── tests/                  # 单元测试
└── requirements.txt        # Python 依赖
```

## 参考资料

- 智身科技机器狗本地文档：`E:\UAV test\UAV-Inspection-Platform-main\docs`
