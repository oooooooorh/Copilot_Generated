"""
使用示例集合
复制对应部分到你的脚本中修改路径即可使用
"""

# ===== 示例 1: 最简单的单视频处理 =====

def example_1_basic():
    """最简单的处理 - 一个视频，一个预设"""
    from video_processor_complete import VideoDeduplicateProcessor
    from batch_processor import BatchProcessor
    
    # 第1步: 指定输入视频
    input_video = "C:/Users/Administrator/Desktop/混剪/角色视频/brookelilcutie/video.mp4"
    
    # 第2步: 创建处理器
    processor = VideoDeduplicateProcessor(
        input_video,
        output_dir="C:/Users/Administrator/Desktop/混剪/output_processed"
    )
    
    # 第3步: 加载预设配置
    batch_proc = BatchProcessor()
    config = batch_proc.configs["preset_configs"]["标准处理"]
    
    # 第4步: 处理
    video = processor.process_full_pipeline(config)
    
    # 第5步: 导出
    processor.export_video(video, "output_final", bitrate='2500k')
    processor.cleanup()
    
    print("✓ 完成！")


# ===== 示例 2: 完整处理 (所有功能) =====

def example_2_full_featured():
    """启用所有功能的完整处理"""
    from video_processor_complete import VideoDeduplicateProcessor
    
    input_video = "input.mp4"
    processor = VideoDeduplicateProcessor(input_video, output_dir="./output")
    
    # 完整配置 - 所有功能都启用
    config = {
        'enable_frame_process': True,
        'aspect_ratio': '9:16',
        'speed_factor': 1.2,
        'color_grade': 'cinematic',
        'watermark': '© 原创作品',
        'watermark_position': 'bottom-right',
        'watermark_opacity': 0.4,
        'flip': None,
        'segment_rearrange': True,
        'captions': ['精彩内容', '敬请期待', '点赞关注'],
        'output_bitrate': '3000k',
    }
    
    video = processor.process_full_pipeline(config)
    processor.export_video(video, "output_full")
    processor.cleanup()


# ===== 示例 3: 仅变速处理 =====

def example_3_speed_only():
    """如果只想要变速，不需要其他处理"""
    from video_processor_complete import VideoDeduplicateProcessor
    
    processor = VideoDeduplicateProcessor("input.mp4")
    
    # 直接调用变速函数
    video = processor.apply_speed_variation(
        processor.clip,
        speed_factor=1.15,
        use_pitch_shift=True
    )
    
    processor.export_video(video, "output_speed_only", bitrate='2200k')
    processor.cleanup()


# ===== 示例 4: 仅宽高比调整 =====

def example_4_aspect_only():
    """只调整宽高比"""
    from video_processor_complete import VideoDeduplicateProcessor
    
    processor = VideoDeduplicateProcessor("input.mp4")
    
    # 调整为 9:16 (竖屏)
    video = processor.resize_aspect_ratio(processor.clip, aspect_ratio="9:16")
    
    processor.export_video(video, "output_aspect", bitrate='2500k')
    processor.cleanup()


# ===== 示例 5: 自定义组合处理 =====

def example_5_custom_combo():
    """自己组合各种处理"""
    from video_processor_complete import VideoDeduplicateProcessor
    
    processor = VideoDeduplicateProcessor("input.mp4")
    video = processor.clip.copy()
    
    # 第1步: 帧处理
    print("处理帧...")
    frame_counter = {'idx': 0}
    total_frames = int(video.fps * video.duration)
    
    def frame_processor(get_frame, t):
        frame = get_frame(t)
        processed = processor.process_frame_neural(frame, frame_counter['idx'])
        frame_counter['idx'] += 1
        return processed
    
    video = video.fl(frame_processor)
    
    # 第2步: 宽高比调整
    print("调整宽高比...")
    video = processor.resize_aspect_ratio(video, "9:16")
    
    # 第3步: 变速
    print("变速处理...")
    video = processor.apply_speed_variation(video, speed_factor=1.15)
    
    # 第4步: 添加水印
    print("添加水印...")
    video = processor.add_dynamic_watermark(video, "原创作品", opacity=0.3)
    
    # 第5步: 导出
    processor.export_video(video, "output_custom")
    processor.cleanup()


# ===== 示例 6: 批量处理整个文件夹 =====

def example_6_batch_folder():
    """处理文件夹中的所有视频"""
    from batch_processor import BatchProcessor
    
    batch_proc = BatchProcessor()
    
    # 处理文件夹中的所有视频
    batch_proc.process_batch(
        input_videos="C:/Users/Administrator/Desktop/混剪/角色视频",
        preset="标准处理",
        output_dir="C:/Users/Administrator/Desktop/混剪/output_processed"
    )


# ===== 示例 7: 生成单个视频的多个变体 =====

def example_7_variants():
    """一个视频生成5个不同的版本，用于多平台分发"""
    from batch_processor import BatchProcessor
    
    batch_proc = BatchProcessor()
    
    # 为单个视频生成5个变体
    batch_proc.create_preset_variations(
        base_video="input.mp4",
        output_count=5  # 生成5个版本
    )
    
    # 结果会是:
    # output_快速处理.mp4
    # output_标准处理.mp4
    # output_深度处理.mp4
    # output_镜像版本.mp4
    # output_极致处理.mp4


# ===== 示例 8: 从配置文件处理 =====

def example_8_config_file():
    """使用配置文件处理多个视频"""
    import json
    from batch_processor import BatchProcessor
    
    # 第1步: 创建配置文件
    config = {
        "preset_configs": {
            "我的预设": {
                'enable_frame_process': True,
                'aspect_ratio': '9:16',
                'speed_factor': 1.15,
                'color_grade': 'cinematic',
                'watermark': '我的作品',
                'watermark_position': 'bottom-right',
                'watermark_opacity': 0.3,
                'flip': None,
                'segment_rearrange': False,
                'captions': [],
                'output_bitrate': '2500k',
            }
        },
        "batch_jobs": [
            {
                "input_video": "videos/video1.mp4",
                "output_name": "video1_processed",
                "preset": "我的预设",
                "enabled": True
            },
            {
                "input_video": "videos/video2.mp4",
                "output_name": "video2_processed",
                "preset": "我的预设",
                "enabled": True
            }
        ]
    }
    
    # 保存配置
    with open("my_config.json", 'w') as f:
        json.dump(config, f, ensure_ascii=False, indent=2)
    
    # 第2步: 处理
    batch_proc = BatchProcessor("my_config.json")
    batch_proc.process_from_config_file()


# ===== 示例 9: 对抖音优化的推荐配置 =====

def example_9_tiktok_optimized():
    """针对抖音平台优化的配置"""
    from video_processor_complete import VideoDeduplicateProcessor
    
    processor = VideoDeduplicateProcessor("input.mp4")
    
    # TikTok 推荐配置
    config = {
        'enable_frame_process': True,
        'aspect_ratio': '9:16',        # 竖屏
        'speed_factor': 1.12,          # 变速12% (不太明显)
        'color_grade': 'warm',         # 暖色调
        'watermark': None,             # 不加水印 (保持清爽)
        'flip': None,
        'segment_rearrange': False,    # 不重组
        'captions': [],
        'output_bitrate': '2800k',     # TikTok推荐高码率
    }
    
    video = processor.process_full_pipeline(config)
    processor.export_video(video, "tiktok_optimized")
    processor.cleanup()


# ===== 示例 10: 对YouTube优化的配置 =====

def example_10_youtube_optimized():
    """针对YouTube平台优化的配置"""
    from video_processor_complete import VideoDeduplicateProcessor
    
    processor = VideoDeduplicateProcessor("input.mp4")
    
    # YouTube 推荐配置
    config = {
        'enable_frame_process': True,
        'aspect_ratio': '16:9',        # 横屏
        'speed_factor': 1.08,          # 轻微变速
        'color_grade': 'cinematic',    # 电影感
        'watermark': '© 2024 Original Content',
        'watermark_position': 'bottom-right',
        'watermark_opacity': 0.2,
        'flip': None,
        'segment_rearrange': False,
        'captions': ['Subscribe', 'Like this video'],
        'output_bitrate': '3500k',     # YouTube支持高码率
    }
    
    video = processor.process_full_pipeline(config)
    processor.export_video(video, "youtube_optimized")
    processor.cleanup()


# ===== 示例 11: 多格式输出 =====

def example_11_multiple_outputs():
    """同时生成多种格式的输出"""
    from batch_processor import BatchProcessor
    
    batch_proc = BatchProcessor()
    
    # 方式1: 生成多个预设版本
    batch_proc.create_preset_variations("input.mp4", output_count=5)
    
    # 方式2: 手动处理每个版本
    from video_processor_complete import VideoDeduplicateProcessor
    
    processor = VideoDeduplicateProcessor("input.mp4")
    
    # 版本A: 用于快速社交媒体 (低码率)
    config_fast = batch_proc.configs["preset_configs"]["快速处理"]
    video_fast = processor.process_full_pipeline(config_fast)
    processor.export_video(video_fast, "output_fast", bitrate='2000k')
    
    # 版本B: 用于专业场景 (高码率)
    config_pro = batch_proc.configs["preset_configs"]["极致处理"]
    video_pro = processor.process_full_pipeline(config_pro)
    processor.export_video(video_pro, "output_pro", bitrate='3500k')
    
    processor.cleanup()


# ===== 示例 12: 自动化脚本 =====

def example_12_automation():
    """完整的自动化脚本 - 监视文件夹并自动处理新视频"""
    import os
    import time
    from pathlib import Path
    from batch_processor import BatchProcessor
    
    watch_folder = "C:/Users/Administrator/Desktop/混剪/待处理"
    output_folder = "C:/Users/Administrator/Desktop/混剪/已处理"
    processed_file = "processed.txt"
    
    # 读取已处理的文件
    processed = set()
    if os.path.exists(processed_file):
        with open(processed_file, 'r') as f:
            processed = set(f.read().strip().split('\n'))
    
    batch_proc = BatchProcessor()
    
    print("开始监视文件夹...")
    while True:
        # 查找新视频
        video_files = list(Path(watch_folder).glob('*.mp4'))
        
        for video_file in video_files:
            if video_file.name not in processed:
                print(f"\n发现新视频: {video_file.name}")
                
                try:
                    batch_proc.process_batch(
                        str(video_file),
                        preset="标准处理",
                        output_dir=output_folder
                    )
                    
                    # 记录已处理
                    processed.add(video_file.name)
                    with open(processed_file, 'a') as f:
                        f.write(f"\n{video_file.name}")
                    
                    print(f"✓ 已处理: {video_file.name}")
                    
                except Exception as e:
                    print(f"❌ 处理失败: {e}")
        
        # 每隔60秒检查一次
        time.sleep(60)


# ===== 主程序 - 选择要运行的示例 =====

if __name__ == "__main__":
    print("""
╔════════════════════════════════════════════════════════════╗
║                   使用示例集合                             ║
╚════════════════════════════════════════════════════════════╝

1. 最简单的单视频处理
2. 完整处理 (所有功能)
3. 仅变速处理
4. 仅宽高比调整
5. 自定义组合处理
6. 批量处理整个文件夹
7. 生成单个视频的多个变体
8. 从配置文件处理
9. 对抖音优化的配置
10. 对YouTube优化的配置
11. 多格式输出
12. 自动化脚本

    """)
    
    # 运行示例1 (取消注释对应行)
    # example_1_basic()
    # example_2_full_featured()
    # example_6_batch_folder()
    # example_7_variants()
    # example_9_tiktok_optimized()
    
    print("✓ 根据需要取消注释 example_X() 来运行对应的示例")
