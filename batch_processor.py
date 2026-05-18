"""
批量视频处理脚本
支持多个视频的批量处理、预设配置、进度跟踪
"""

import os
import sys
import json
from pathlib import Path
from video_processor_complete import VideoDeduplicateProcessor
import time


class BatchProcessor:
    """批量处理管理器"""
    
    def __init__(self, config_file="processing_config.json"):
        self.config_file = config_file
        self.configs = self.load_config()
        self.processed_count = 0
        self.failed_count = 0
        self.results = []
    
    def load_config(self):
        """加载配置文件"""
        if os.path.exists(self.config_file):
            with open(self.config_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            # 返回默认配置
            return self.get_default_config()
    
    def get_default_config(self):
        """获取默认配置"""
        return {
            "preset_configs": {
                "快速处理": {
                    'enable_frame_process': True,
                    'aspect_ratio': '9:16',
                    'speed_factor': 1.12,
                    'color_grade': 'warm',
                    'watermark': None,
                    'flip': None,
                    'segment_rearrange': False,
                    'captions': [],
                    'output_bitrate': '2000k',
                },
                "标准处理": {
                    'enable_frame_process': True,
                    'aspect_ratio': '9:16',
                    'speed_factor': 1.15,
                    'color_grade': 'cinematic',
                    'watermark': '原创作品',
                    'watermark_position': 'bottom-right',
                    'watermark_opacity': 0.3,
                    'flip': None,
                    'segment_rearrange': False,
                    'captions': [],
                    'output_bitrate': '2500k',
                },
                "深度处理": {
                    'enable_frame_process': True,
                    'aspect_ratio': '9:16',
                    'speed_factor': 1.18,
                    'color_grade': 'vintage',
                    'watermark': '原创内容',
                    'watermark_position': 'bottom-right',
                    'watermark_opacity': 0.4,
                    'flip': 'horizontal',
                    'segment_rearrange': True,
                    'captions': ['精彩内容', '敬请期待'],
                    'output_bitrate': '2800k',
                },
                "极致处理": {
                    'enable_frame_process': True,
                    'aspect_ratio': '4:5',
                    'speed_factor': 1.25,
                    'color_grade': 'cinematic',
                    'watermark': '✨ 原创 ✨',
                    'watermark_position': 'bottom-right',
                    'watermark_opacity': 0.35,
                    'flip': None,
                    'segment_rearrange': True,
                    'captions': ['高能预警', '精彩继续', '点赞关注'],
                    'output_bitrate': '3000k',
                },
                "镜像版本": {
                    'enable_frame_process': True,
                    'aspect_ratio': '9:16',
                    'speed_factor': 1.12,
                    'color_grade': 'cool',
                    'watermark': None,
                    'flip': 'horizontal',
                    'segment_rearrange': False,
                    'captions': [],
                    'output_bitrate': '2200k',
                },
            },
            "batch_jobs": [
                # {
                #     "input_video": "videos/video1.mp4",
                #     "output_name": "video1_processed",
                #     "preset": "标准处理",
                #     "enabled": True
                # }
            ]
        }
    
    def save_default_config(self):
        """保存默认配置到文件"""
        config = self.get_default_config()
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
        print(f"✓ 默认配置已保存到: {self.config_file}")
    
    def process_batch(self, input_videos, preset="标准处理", output_dir="./output_processed"):
        """
        批量处理视频
        
        Args:
            input_videos: 输入视频列表 (支持路径或文件夹)
            preset: 预设名称
            output_dir: 输出目录
        """
        if isinstance(input_videos, str):
            # 如果是文件夹，获取所有视频文件
            if os.path.isdir(input_videos):
                video_files = [
                    os.path.join(input_videos, f) 
                    for f in os.listdir(input_videos)
                    if f.lower().endswith(('.mp4', '.avi', '.mov', '.mkv'))
                ]
            else:
                video_files = [input_videos]
        else:
            video_files = input_videos
        
        preset_config = self.configs["preset_configs"].get(preset)
        if not preset_config:
            print(f"❌ 预设不存在: {preset}")
            return
        
        print(f"\n{'='*60}")
        print(f"批量处理开始 | 预设: {preset} | 文件数: {len(video_files)}")
        print(f"{'='*60}\n")
        
        for idx, video_path in enumerate(video_files, 1):
            if not os.path.exists(video_path):
                print(f"⚠️  [{idx}/{len(video_files)}] 文件不存在: {video_path}")
                self.failed_count += 1
                continue
            
            try:
                print(f"\n📹 [{idx}/{len(video_files)}] 处理中: {os.path.basename(video_path)}")
                start_time = time.time()
                
                processor = VideoDeduplicateProcessor(video_path, output_dir)
                
                # 生成输出名称
                filename = os.path.splitext(os.path.basename(video_path))[0]
                output_name = f"{filename}_{preset}"
                
                # 处理视频
                video = processor.process_full_pipeline(preset_config)
                output_path = processor.export_video(
                    video,
                    output_name,
                    bitrate=preset_config.get('output_bitrate', '2500k')
                )
                processor.cleanup()
                
                elapsed = time.time() - start_time
                self.processed_count += 1
                
                result = {
                    'input': video_path,
                    'output': output_path,
                    'preset': preset,
                    'elapsed_time': f"{elapsed:.1f}s",
                    'status': '✓ 成功'
                }
                self.results.append(result)
                
                print(f"✓ 完成！耗时: {elapsed:.1f}s")
                
            except Exception as e:
                print(f"❌ 处理失败: {str(e)}")
                self.failed_count += 1
                self.results.append({
                    'input': video_path,
                    'status': f'❌ 失败: {str(e)}'
                })
        
        self.print_summary()
    
    def process_from_config_file(self):
        """从配置文件读取任务并处理"""
        jobs = self.configs.get("batch_jobs", [])
        
        for job in jobs:
            if not job.get('enabled', False):
                continue
            
            input_video = job.get('input_video')
            output_name = job.get('output_name')
            preset = job.get('preset', '标准处理')
            
            print(f"\n🎬 任务: {output_name} | 预设: {preset}")
            
            try:
                processor = VideoDeduplicateProcessor(input_video)
                preset_config = self.configs["preset_configs"][preset]
                
                video = processor.process_full_pipeline(preset_config)
                processor.export_video(video, output_name)
                processor.cleanup()
                
                self.processed_count += 1
                
            except Exception as e:
                print(f"❌ 失败: {str(e)}")
                self.failed_count += 1
    
    def print_summary(self):
        """打印处理摘要"""
        print(f"\n{'='*60}")
        print("批量处理总结")
        print(f"{'='*60}")
        print(f"✓ 成功: {self.processed_count}")
        print(f"❌ 失败: {self.failed_count}")
        print(f"总计: {self.processed_count + self.failed_count}")
        
        if self.results:
            print(f"\n{'='*60}")
            print("详细结果:")
            print(f"{'='*60}")
            for result in self.results:
                print(f"\n{result.get('status', '')}")
                print(f"  输入: {result.get('input', '')}")
                if 'output' in result:
                    print(f"  输出: {result.get('output', '')}")
                if 'elapsed_time' in result:
                    print(f"  耗时: {result.get('elapsed_time', '')}")
    
    def create_preset_variations(self, base_video, output_count=5):
        """
        创建单个视频的多个变体
        用于一个内容多平台分发
        """
        print(f"\n{'='*60}")
        print(f"生成视频变体 | 数量: {output_count}")
        print(f"{'='*60}\n")
        
        presets = ["快速处理", "标准处理", "深度处理", "镜像版本", "极致处理"]
        presets = presets[:output_count]
        
        processor = VideoDeduplicateProcessor(base_video)
        
        for preset in presets:
            try:
                print(f"\n生成预设: {preset}")
                preset_config = self.configs["preset_configs"][preset]
                video = processor.process_full_pipeline(preset_config)
                
                filename = os.path.splitext(os.path.basename(base_video))[0]
                output_name = f"{filename}_{preset}"
                
                processor.export_video(
                    video,
                    output_name,
                    bitrate=preset_config.get('output_bitrate', '2500k')
                )
                self.processed_count += 1
                
            except Exception as e:
                print(f"❌ 生成失败: {str(e)}")
                self.failed_count += 1
        
        processor.cleanup()
        self.print_summary()


# ============= CLI 命令行工具 =============

def main():
    import argparse
    
    parser = argparse.ArgumentParser(
        description="视频深度去重处理工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 批量处理文件夹中的所有视频
  python batch_processor.py batch videos/ --preset 标准处理
  
  # 处理单个视频并生成多个变体
  python batch_processor.py variants input.mp4 --count 5
  
  # 生成默认配置文件
  python batch_processor.py config
  
  # 从配置文件读取任务
  python batch_processor.py config-job
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='命令')
    
    # 批量处理命令
    batch_parser = subparsers.add_parser('batch', help='批量处理视频')
    batch_parser.add_argument('input', help='输入视频或文件夹')
    batch_parser.add_argument('--preset', default='标准处理', help='预设名称')
    batch_parser.add_argument('--output', default='./output_processed', help='输出目录')
    
    # 生成变体命令
    variants_parser = subparsers.add_parser('variants', help='生成视频变体')
    variants_parser.add_argument('input', help='输入视频')
    variants_parser.add_argument('--count', type=int, default=5, help='生成数量')
    
    # 配置命令
    subparsers.add_parser('config', help='生成默认配置文件')
    subparsers.add_parser('config-job', help='从配置文件处理任务')
    
    # 列表命令
    subparsers.add_parser('list-presets', help='列出所有预设')
    
    args = parser.parse_args()
    
    processor = BatchProcessor()
    
    if args.command == 'batch':
        processor.process_batch(args.input, args.preset, args.output)
    
    elif args.command == 'variants':
        processor.create_preset_variations(args.input, args.count)
    
    elif args.command == 'config':
        processor.save_default_config()
    
    elif args.command == 'config-job':
        processor.process_from_config_file()
    
    elif args.command == 'list-presets':
        print("\n可用预设:")
        for name in processor.configs["preset_configs"].keys():
            print(f"  • {name}")
    
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
