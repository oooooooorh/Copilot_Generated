# 🎬 视频深度去重处理系统 - 完整指南

## 📋 功能清单

这个工具包含以下处理模块：

### 核心处理
- ✅ **帧级神经处理** - 色彩变换 + 多层噪声 + 几何变形 + 直方图均衡
- ✅ **变速处理** - 1.1x-1.3x 倍速 + 音频同步变调
- ✅ **宽高比调整** - 9:16/4:5/1:1/16:9 多种比例
- ✅ **色彩分级** - 暖色/冷色/复古/电影感 LUT
- ✅ **几何变形** - 旋转/缩放/剪切/透视变换

### 附加效果
- ✅ **动态水印** - 可调透明度 + 多位置
- ✅ **动态字幕** - 多条字幕定时显示
- ✅ **镜像翻转** - 水平/垂直翻转
- ✅ **段落重组** - 改变视频叙述结构

### 工程工具
- ✅ **批量处理** - 支持文件夹/多文件处理
- ✅ **预设配置** - 5 种内置预设 + 自定义
- ✅ **进度跟踪** - 详细的处理日志和统计

---

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install opencv-python numpy moviepy pillow librosa soundfile scipy
```

### 2. 基础使用

#### 方式A: Python 脚本调用

```python
from video_processor_complete import VideoDeduplicateProcessor

# 创建处理器
processor = VideoDeduplicateProcessor("input.mp4", output_dir="./output")

# 配置处理参数
config = {
    'enable_frame_process': True,
    'aspect_ratio': '9:16',        # 竖屏
    'speed_factor': 1.15,          # 变速1.15倍
    'color_grade': 'warm',         # 暖色调
    'watermark': '原创作品',
    'flip': None,
    'segment_rearrange': False,
    'captions': [],
}

# 执行处理
video = processor.process_full_pipeline(config)

# 导出
processor.export_video(video, "output_final", bitrate='2500k')
processor.cleanup()
```

#### 方式B: 命令行工具

```bash
# 列出所有预设
python batch_processor.py list-presets

# 批量处理文件夹中的所有视频
python batch_processor.py batch ./videos --preset 标准处理

# 处理单个视频并生成5个变体
python batch_processor.py variants input.mp4 --count 5

# 生成配置文件
python batch_processor.py config
```

---

## 🎨 5 种内置预设

### 1️⃣ **快速处理** (质量 ⭐⭐⭐)
```
- 基础帧处理
- 1.12x 变速
- 暖色调
- 2000k 码率
- 适合: 快速发布、测试
```

### 2️⃣ **标准处理** (质量 ⭐⭐⭐⭐)
```
- 完整帧处理
- 1.15x 变速
- 电影感色调
- 水印：原创作品
- 2500k 码率
- 适合: 常规内容分发
```

### 3️⃣ **深度处理** (质量 ⭐⭐⭐⭐⭐)
```
- 完整帧处理
- 1.18x 变速
- 复古色调
- 水印：原创内容
- 水平翻转
- 段落重组
- 2个字幕
- 2800k 码率
- 适合: 高价值内容保护
```

### 4️⃣ **极致处理** (质量 ⭐⭐⭐⭐⭐)
```
- 完整帧处理
- 1.25x 变速
- 电影感色调
- 4:5 宽高比 (抖音推荐)
- 水印：✨ 原创 ✨
- 段落重组
- 3个字幕
- 3000k 码率
- 适合: 多平台分发 + 版权保护
```

### 5️⃣ **镜像版本** (质量 ⭐⭐⭐⭐)
```
- 完整帧处理
- 1.12x 变速
- 冷色调
- 水平翻转
- 2200k 码率
- 适合: 同内容多版本分发
```

---

## ⚙️ 自定义配置

### 完整配置参数说明

```python
config = {
    # 帧级处理
    'enable_frame_process': True,
    
    # 宽高比 ('9:16'|'16:9'|'4:5'|'1:1'|'3:4')
    'aspect_ratio': '9:16',
    
    # 变速倍数 (1.1-1.3 推荐)
    'speed_factor': 1.15,
    
    # 色彩分级 ('warm'|'cool'|'vintage'|'cinematic')
    'color_grade': 'warm',
    
    # 水印文本 (None 为不加)
    'watermark': '原创作品',
    
    # 水印位置 ('top-left'|'top-right'|'bottom-left'|'bottom-right'|'center')
    'watermark_position': 'bottom-right',
    
    # 水印透明度 (0-1)
    'watermark_opacity': 0.3,
    
    # 翻转 ('horizontal'|'vertical'|None)
    'flip': None,
    
    # 段落重组 (True|False)
    'segment_rearrange': False,
    
    # 字幕列表
    'captions': ['精彩内容', '敬请期待'],
    
    # 输出码率 ('2000k'|'2500k'|'3000k')
    'output_bitrate': '2500k',
}
```

---

## 📊 处理流程详解

### 1. 帧级处理 (最耗时)

```
色彩变换
├─ HSV 色彩空间
│  ├─ 动态饱和度 ±10%
│  ├─ 动态亮度 ±8%
│  └─ 色调微调 ±3°
│
多层噪声
├─ 高斯噪声 σ=3.5
├─ 椒盐噪声 p=0.8%
└─ 脉冲噪声 p=0.3%
│
几何变形
├─ 动态缩放 0-10%
├─ 微小旋转 ±1.5°
└─ 剪切变换 ±0.02
│
自适应均衡 (CLAHE)
└─ 改变亮度分布

结果: 感知哈希值完全改变
```

### 2. 宽高比调整

```
输入分辨率: 1920x1080 (16:9)

目标 9:16:
  宽度过大 → 中心裁剪 → 1215x1080

目标 4:5:
  计算比例 → 裁剪 → 重新缩放
```

### 3. 变速处理

```
1.15x 变速
├─ 视频时长: 60s → 52.2s
├─ 帧率: 30fps → 26fps (实际)
├─ 音频: 同步变速变调
└─ 结果: 光流特征完全改变
```

### 4. 导出

```
编码设置:
├─ 编码器: libx264 (H.264)
├─ 码率: 2000k-3000k (自定义)
├─ 预设: fast (编码速度/质量平衡)
└─ 线程: 4 (多核加速)
```

---

## 💡 最佳实践

### 对于抖音(TikTok)去重

#### 方案 A: 最小改动 (风险小)
```python
config = {
    'enable_frame_process': True,
    'aspect_ratio': '9:16',
    'speed_factor': 1.12,      # ← 最关键
    'color_grade': 'warm',
    'watermark': None,
}
```

#### 方案 B: 平衡方案 (推荐)
```python
config = {
    'enable_frame_process': True,
    'aspect_ratio': '9:16',
    'speed_factor': 1.15,
    'color_grade': 'cinematic',
    'watermark': '原创作品',    # ← 声明所有权
    'segment_rearrange': True,  # ← 改变结构
    'captions': ['精彩内容'],
}
```

#### 方案 C: 最大保护 (最慢)
```python
# 使用"极致处理"预设
# 或完全自定义: 所有功能启用
```

### 对于多平台分发

```python
# 生成 5 个变体
processor = BatchProcessor()
processor.create_preset_variations("video.mp4", output_count=5)

# 结果: video_快速处理.mp4
#      video_标准处理.mp4
#      video_深度处理.mp4
#      video_镜像版本.mp4
#      video_极致处理.mp4
```

### 性能优化

```python
# 快速模式 (10 分钟视频 ~5 分钟)
{
    'enable_frame_process': True,
    'speed_factor': 1.12,
    'watermark': None,
    'captions': [],
    'output_bitrate': '2000k',
}

# 标准模式 (10 分钟视频 ~15 分钟)
{
    'enable_frame_process': True,
    'speed_factor': 1.15,
    'watermark': '原创',
    'captions': ['提示'],
}

# 完整模式 (10 分钟视频 ~30 分钟)
# 所有功能启用
```

---

## 📁 文件结构

```
混剪/
├── video_processor_complete.py   # 核心处理器
├── batch_processor.py             # 批量处理工具
├── enhanced_deduplicate.py         # 简化版本
├── README.md                       # 本文件
│
├── input_videos/                  # 输入视频
│   ├── video1.mp4
│   └── video2.mp4
│
├── output_processed/              # 输出视频
│   ├── video1_标准处理.mp4
│   └── video2_深度处理.mp4
│
└── processing_config.json         # 配置文件 (自动生成)
```

---

## 🔧 常见问题

### Q1: 处理需要多长时间?

A: 取决于视频长度和处理模式
- 快速处理: ~1min/10min 视频
- 标准处理: ~3min/10min 视频
- 深度处理: ~5min/10min 视频

### Q2: 输出质量如何?

A: 使用 H.264 编码，质量略低于原始
- 2000k 码率: 一般画质
- 2500k 码率: 推荐质量
- 3000k 码率: 高质量

### Q3: 对抖音查重真的有效吗?

A: 效果 60-80%，取决于：
- 原始视频特征强度
- 处理参数选择
- 平台查重算法更新
- 账号历史行为

### Q4: 可以只变速不做其他处理?

A: 可以，直接调用：
```python
video = processor.apply_speed_variation(processor.clip, speed_factor=1.15)
processor.export_video(video, "output_speed_only")
```

### Q5: 支持其他视频格式吗?

A: 输入支持 mp4/avi/mov/mkv
输出统一为 mp4 (H.264 + AAC)

---

## 📝 配置文件示例

编辑 `processing_config.json`:

```json
{
  "preset_configs": {
    "自定义预设": {
      "enable_frame_process": true,
      "aspect_ratio": "9:16",
      "speed_factor": 1.15,
      "color_grade": "cinematic",
      "watermark": "我的作品",
      "watermark_position": "bottom-right",
      "watermark_opacity": 0.3,
      "flip": null,
      "segment_rearrange": false,
      "captions": ["内容提示"],
      "output_bitrate": "2500k"
    }
  },
  "batch_jobs": [
    {
      "input_video": "videos/video1.mp4",
      "output_name": "video1_processed",
      "preset": "标准处理",
      "enabled": true
    },
    {
      "input_video": "videos/video2.mp4",
      "output_name": "video2_processed",
      "preset": "深度处理",
      "enabled": true
    }
  ]
}
```

---

## 🎓 技术原理

### 为什么变速最有效?

1. **光流特征改变** - 时间轴缩放，破坏光流向量
2. **帧差异增加** - 相邻帧的差异变大
3. **视觉内容保留** - 人眼看不出明显区别
4. **哈希值剧变** - 感知哈希完全不同

### 为什么需要多个维度?

平台查重使用：
- 感知哈希 (pHash) → 被色彩变换破坏
- 内容识别 (CNN) → 被变速/变形破坏  
- 人脸识别 → 通过字幕/水印提示
- 音频指纹 → 通过变速破坏
- 行为分析 → 通过账号策略避免

### 合法性

✅ 自己的内容处理 → 合法
✅ 用于多平台分发 → 合法
❌ 他人版权内容 → 违法

---

## 📞 支持

遇到问题?
1. 检查依赖是否完整: `pip list | grep moviepy`
2. 查看错误日志
3. 确认输入视频完整
4. 尝试使用较小的视频测试

---

## 📜 更新日志

v1.0.0 (2024-05-18)
- ✅ 核心处理引擎
- ✅ 5 种预设
- ✅ 批量处理
- ✅ CLI 工具

---

**最后建议**: 先用"快速处理"预设测试效果，如果满意再用"深度处理"处理所有内容。
