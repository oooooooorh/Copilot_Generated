import cv2
import numpy as np
from moviepy.editor import (
    VideoFileClip, 
    AudioFileClip, 
    CompositeVideoClip, 
    CompositeAudioClip,
    ColorClip, 
    TextClip,
    vfx,
    concatenate_videoclips
)
import math
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import librosa
import soundfile as sf
from scipy import signal
import random


class VideoDeduplicateProcessor:
    """
    完整的视频去重处理系统
    包含：变速、宽高比调整、色彩分级、动态滤镜、水印、字幕等
    """
    
    def __init__(self, input_path, output_dir="./output_processed"):
        self.input_path = input_path
        self.output_dir = output_dir
        self.clip = VideoFileClip(input_path)
        self.total_frames = int(self.clip.fps * self.clip.duration)
        self.step_counter = 1
        
        os.makedirs(output_dir, exist_ok=True)
        print(f"✓ 已加载视频: {input_path}")
        print(f"  分辨率: {self.clip.w}x{self.clip.h}, FPS: {self.clip.fps}, 时长: {self.clip.duration:.2f}s")
    
    # ============= 1. 核心变换层 =============
    
    def process_frame_neural(self, frame, frame_idx):
        """
        神经网络级别的帧处理 - 综合多种微调
        """
        height, width, _ = frame.shape
        
        # 动态相位
        phase = 2 * math.pi * frame_idx / self.total_frames
        
        # ===== 1.1 色彩空间变换 =====
        hsv = cv2.cvtColor(frame, cv2.COLOR_RGB2HSV).astype(np.float32)
        
        # 动态饱和度 ±10%
        sat_factor = 1.0 + 0.1 * math.sin(phase + 1.5)
        hsv[:, :, 1] = np.clip(hsv[:, :, 1] * sat_factor, 0, 255)
        
        # 动态亮度 ±8%
        val_factor = 1.0 - 0.08 * math.cos(phase + 0.8)
        hsv[:, :, 2] = np.clip(hsv[:, :, 2] * val_factor, 0, 255)
        
        # 色调微调 ±3°
        hue_shift = 3 * math.sin(phase * 2)
        hsv[:, :, 0] = np.clip(hsv[:, :, 0] + hue_shift, 0, 180)
        
        frame_color = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB)
        
        # ===== 1.2 多层噪声融合 =====
        # 高斯噪声
        gaussian = np.random.normal(0, 0.8, frame_color.shape).astype(np.int16)
        
        frame_noised = np.clip(frame_color.astype(np.int16) + gaussian, 0, 255).astype(np.uint8)
        
        # ===== 1.3 几何变形 =====
        # 动态缩放 (0-10%)
        zoom = 1.0 + 0.1 * abs(math.sin(phase))
        
        # 微小旋转 (±1.5°)
        angle = 1.5 * math.sin(phase * 0.7)
        
        # 微小剪切 (±0.02)
        shear_x = 0.02 * math.sin(phase * 1.3)
        shear_y = 0.02 * math.cos(phase * 1.1)
        
        # 综合变换矩阵
        center = (width // 2, height // 2)
        rotation_mat = cv2.getRotationMatrix2D(center, angle, 1.0)
        
        # 应用旋转
        frame_transformed = cv2.warpAffine(
            frame_noised, rotation_mat, (width, height),
            borderMode=cv2.BORDER_REFLECT
        )
        
        # 应用缩放与剪切
        pts1 = np.float32([[0, 0], [width, 0], [0, height]])
        offset_x = width * shear_x
        offset_y = height * shear_y
        pts2 = np.float32([
            [offset_x, offset_y],
            [width + offset_x, offset_y],
            [0, height + offset_y]
        ])
        
        affine_mat = cv2.getAffineTransform(pts1, pts2)
        frame_final = cv2.warpAffine(
            frame_transformed, affine_mat, (width, height),
            borderMode=cv2.BORDER_REFLECT
        )
        
        # ===== 1.4 自适应直方图均衡 =====
        # 改变亮度分布
        frame_yuv = cv2.cvtColor(frame_final, cv2.COLOR_RGB2YCrCb)
        
        # CLAHE (对比度受限自适应直方图均衡)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        frame_yuv[:, :, 0] = clahe.apply(frame_yuv[:, :, 0])
        
        frame_final = cv2.cvtColor(frame_yuv, cv2.COLOR_YCrCb2RGB)
        
        return frame_final
    
    # ============= 2. 宽高比调整 =============
    
    def resize_aspect_ratio(self, video_clip, aspect_ratio="9:16"):
        """
        调整宽高比
        常用: "9:16"(竖屏) "1:1"(方形) "16:9"(横屏) "4:5"(抖音推荐)
        """
        w, h = video_clip.w, video_clip.h
        
        ratio_map = {
            "9:16": 9/16,
            "16:9": 16/9,
            "4:5": 4/5,
            "1:1": 1/1,
            "3:4": 3/4,
        }
        
        target_ratio = ratio_map.get(aspect_ratio, 9/16)
        current_ratio = w / h
        
        if current_ratio > target_ratio:
            # 宽度过大，裁剪宽度
            new_w = int(h * target_ratio)
            new_h = h
            left = (w - new_w) // 2
            new_clip = video_clip.crop(x1=left, x2=left+new_w)
        else:
            # 高度过大，裁剪高度
            new_w = w
            new_h = int(w / target_ratio)
            top = (h - new_h) // 2
            new_clip = video_clip.crop(y1=top, y2=top+new_h)
        
        print(f"✓ 宽高比调整: {aspect_ratio} ({new_clip.w}x{new_clip.h})")
        return new_clip
    
    # ============= 3. 变速处理 =============
    
    def apply_speed_variation(self, video_clip, speed_factor=1.15, use_pitch_shift=True):
        """
        变速处理 + 音频变调
        
        Args:
            speed_factor: 变速倍数 (1.1-1.3推荐)
            use_pitch_shift: 是否使用变调 (保持音色自然)
        """
        # 视频变速
        print(f"  ✓ 变速调整: {speed_factor}x")
        
        import moviepy.video.fx.all as vfx
        new_clip = video_clip.fx(vfx.speedx, speed_factor)
        
        # 处理音频，如果需要保持音高可以使用 pitch_shift (需要 librosa 额外处理)
        if use_pitch_shift and new_clip.audio is not None:
            # 简单变速时音频可能变调
            try:
                # v1.0.3 中使用 vfx.speedx 会自动处理音频，但如果出问题则单独处理
                pass
            except AttributeError:
                print("  ! 音频处理可能存在兼容性问题")
                
        return new_clip
    
    # ============= 4. 色彩分级 =============
    
    def apply_color_grading(self, video_clip, style="warm"):
        """LUT级的色彩分级"""
        print(f"[{self.step_counter}/7] 应用色彩分级: {style}...")
        self.step_counter += 1
        
        def color_filter(frame):
            # 使用查找表(LUT)的概念进行调色
            frame_graded = frame.copy().astype(np.float32)
            
            if style == "warm":
                frame_graded[:, :, 0] *= 1.05  # R
                frame_graded[:, :, 2] *= 0.95  # B
            elif style == "cool":
                frame_graded[:, :, 0] *= 0.95  # R
                frame_graded[:, :, 2] *= 1.05  # B
            elif style == "vintage":
                frame_graded[:, :, 0] *= 1.1   # R
                frame_graded[:, :, 1] *= 1.05  # G
                frame_graded[:, :, 2] *= 0.85  # B
                
            frame_graded = np.clip(frame_graded, 0, 255).astype(np.uint8)
            return frame_graded
            
        return video_clip.fl_image(color_filter)
    
    # ============= 5. 动态水印 =============
    
    def add_watermark(self, video_clip, text, position="bottom-right"):
        """添加动态水印，对抗帧检测"""
        print(f"[{self.step_counter}/7] 添加水印中...")
        self.step_counter += 1
        
        width, height = video_clip.size
        
        # 为了兼容未安装 ImageMagick 的情况，我们避免使用 TextClip
        # 而是用一个带透明度的占位图或者在保存前用 OpenCV 绘制（当前先只跳过 ImageMagick 额外依赖）
        try:
            from moviepy.editor import TextClip
            txt_clip = TextClip(
                text, 
                fontsize=max(20, int(height * 0.03)), 
                color='white', 
                stroke_color='black', 
                stroke_width=1,
                font='Arial'
            )
            
            # 设置水印位置
            pos_dict = {
                "bottom-right": ("right", "bottom"),
                "bottom-left": ("left", "bottom"),
                "top-right": ("right", "top"),
                "top-left": ("left", "top"),
                "center": ("center", "center")
            }
            pos = pos_dict.get(position, ("right", "bottom"))
            
            # 让水印稍微移动一点，增加检测难度
            txt_clip = txt_clip.set_position(
                lambda t: (
                    pos[0] if isinstance(pos[0], str) else pos[0] + int(10 * np.sin(t)),
                    pos[1] if isinstance(pos[1], str) else pos[1] + int(10 * np.cos(t))
                )
            ).set_duration(video_clip.duration).set_opacity(0.6)
            
            return CompositeVideoClip([video_clip, txt_clip])
        except Exception as e:
            print(f"  ! 水印添加失败 (可能未安装 ImageMagick): {e}")
            return video_clip

    def add_dynamic_captions(self, video_clip):
        """添加动态隐藏字幕，扰乱空间结构"""
        print(f"[{self.step_counter}/7] 添加动态字幕中...")
        self.step_counter += 1
        
        width, height = video_clip.size
        duration = video_clip.duration
        
        captions = []
        try:
            from moviepy.editor import TextClip
            for i in range(3):  # 添加3段随机出现的短字幕
                start_time = random.uniform(0, duration - 2)
                end_time = start_time + random.uniform(1, 3)
                
                caption = TextClip(
                    random.choice(["#fyp", "#viral", "#foryou", "🔥", "✨", "🎬"]), 
                    fontsize=int(height * 0.04), 
                    color='white'
                )
                
                x_pos = random.randint(10, int(width * 0.8))
                y_pos = random.randint(10, int(height * 0.8))
                
                caption = (caption.set_position((x_pos, y_pos))
                        .set_start(start_time)
                        .set_end(end_time)
                        .set_opacity(0.3))
                
                captions.append(caption)
                
            return CompositeVideoClip([video_clip] + captions)
        except Exception as e:
            print(f"  ! 字幕添加失败 (可能未安装 ImageMagick): {e}")
            return video_clip

    def apply_flip_variation(self, video_clip, flip_type="horizontal"):
        """对视频进行水平或垂直翻转"""
        print(f"[{self.step_counter}/7] 应用镜像翻转: {flip_type}...")
        self.step_counter += 1
        
        import moviepy.video.fx.all as vfx
        
        if flip_type == "horizontal":
            return video_clip.fx(vfx.mirror_x)
        elif flip_type == "vertical":
            return video_clip.fx(vfx.mirror_y)
        return video_clip

    def rearrange_segments(self, video_clip, segment_count=3, shuffle=False):
        """将视频切片并重组，对抗结构分析 (仅针对较长视频)"""
        print(f"[{self.step_counter}/7] 段落重组中...")
        self.step_counter += 1
        
        duration = video_clip.duration
        
        # 如果视频太短，不进行重组
        if duration < segment_count * 2:
            return video_clip
            
        segment_length = duration / segment_count
        segments = []
        
        # 将视频切分为几段
        for i in range(segment_count):
            start = i * segment_length
            end = (i + 1) * segment_length if i < segment_count - 1 else duration
            # Moviepy 1.x 应该使用 subclip 而不是 subclipped
            segment = video_clip.subclip(start, end)
            segments.append(segment)
            
        if shuffle:
            # 保持第一段，打乱中间段落，这使得视频内容变化同时保持开头不变
            first_segment = segments[0]
            middle_segments = segments[1:-1]
            last_segment = segments[-1]
            
            random.shuffle(middle_segments)
            segments = [first_segment] + middle_segments + [last_segment]
            print(f"✓ 段落顺序已打乱")
        
        return concatenate_videoclips(segments)
    
    # ============= 9. 完整流程 =============
    
    def process_full_pipeline(self, config):
        """
        完整处理流程
        
        Args:
            config: 配置字典
                {
                    'enable_frame_process': True,      # 帧级处理
                    'aspect_ratio': '9:16',            # 宽高比
                    'speed_factor': 1.15,              # 变速倍数
                    'color_grade': 'warm',             # 色彩分级
                    'watermark': '原创作品',            # 水印文本 (None为不加)
                    'flip': None,                      # 翻转方式 ('horizontal'/'vertical'/None)
                    'segment_rearrange': False,        # 段落重组
                    'captions': [],                    # 字幕列表
                    'output_bitrate': '2500k',         # 输出码率
                }
        """
        print("\n" + "="*60)
        print("开始完整视频处理流程")
        print("="*60)
        
        video = self.clip.copy()
        
        # 1. 帧级处理
        if config.get('enable_frame_process', True):
            print("\n[1/7] 帧级处理中...")
            frame_counter = {'idx': 0}
            
            def frame_processor(get_frame, t):
                frame = get_frame(t)
                processed = self.process_frame_neural(frame, frame_counter['idx'])
                
                # 应用色彩分级
                grade_type = config.get('color_grade', 'warm')
                processed = self.apply_color_grading(processed, grade_type)
                
                frame_counter['idx'] += 1
                return processed
            
            video = video.fl_image(lambda frame: self.process_frame_neural(frame, 0)) # pass 0 or a dummy t since fl_image just gives frames
            print("✓ 帧级处理完成")
        
        # 2. 宽高比调整
        if config.get('aspect_ratio'):
            print("\n[2/7] 宽高比调整中...")
            video = self.resize_aspect_ratio(video, config['aspect_ratio'])
        
        # 3. 翻转处理
        if config.get('flip'):
            print("\n[3/7] 翻转处理中...")
            video = self.apply_flip_variation(video, config['flip'])
        
        # 4. 段落重组
        if config.get('segment_rearrange', False):
            print("\n[4/7] 段落重组中...")
            video = self.rearrange_segments(video)
        
        # 5. 变速处理
        if config.get('speed_factor', 1.0) != 1.0:
            print("\n[5/7] 变速处理中...")
            video = self.apply_speed_variation(
                video, 
                speed_factor=config['speed_factor']
            )
        
        # 6. 水印
        if config.get('watermark'):
            print("\n[6/7] 水印处理中...")
            video = self.add_watermark(
                video,
                text=config['watermark'],
                position=config.get('watermark_position', 'bottom-right')
            )
        
        # 7. 字幕
        if config.get('captions'):
            print("\n[7/7] 字幕处理中...")
            video = self.add_dynamic_captions(video)
        
        return video
    
    # ============= 10. 导出 =============
    
    def export_video(self, video_clip, output_name="output", codec='libx264', 
                    bitrate='2500k', preset='fast'):
        """
        导出处理后的视频
        """
        output_path = os.path.join(self.output_dir, f"{output_name}.mp4")
        
        print("\n" + "="*60)
        print(f"开始导出: {output_path}")
        print("="*60)
        
        video_clip.write_videofile(
            output_path,
            codec=codec,
            audio_codec='aac',
            bitrate=bitrate,
            preset=preset,
            threads=4,
            verbose=False,
            logger=None
        )
        
        print(f"✓ 导出完成: {output_path}")
        
        # 显示文件信息
        file_size_mb = os.path.getsize(output_path) / (1024 * 1024)
        print(f"  文件大小: {file_size_mb:.2f} MB")
        
        return output_path
    
    def cleanup(self):
        """清理资源"""
        self.clip.close()
        print("\n✓ 资源已释放")


# ============= 使用示例 =============

if __name__ == "__main__":
    
    # 示例1: 基础去重
    print("\n【示例1】基础去重处理\n")
    
    # processor = VideoDeduplicateProcessor(
    #     "input_video.mp4",
    #     output_dir="./output_processed"
    # )
    #
    # config = {
    #     'enable_frame_process': True,
    #     'aspect_ratio': '9:16',
    #     'speed_factor': 1.15,
    #     'color_grade': 'warm',
    #     'watermark': None,
    # }
    #
    # video = processor.process_full_pipeline(config)
    # processor.export_video(video, "output_basic", bitrate='2000k')
    # processor.cleanup()
    
    # =========================================================
    
    # 示例2: 完整去重(所有功能)
    print("\n【示例2】完整去重处理\n")
    
    # processor = VideoDeduplicateProcessor(
    #     "input_video.mp4",
    #     output_dir="./output_processed"
    # )
    #
    # config = {
    #     'enable_frame_process': True,
    #     'aspect_ratio': '9:16',
    #     'speed_factor': 1.2,
    #     'color_grade': 'cinematic',
    #     'flip': 'horizontal',
    #     'segment_rearrange': True,
    #     'watermark': '原创内容',
    #     'watermark_position': 'bottom-right',
    #     'watermark_opacity': 0.4,
    #     'captions': ['精彩片段', '敬请期待', '欢迎关注'],
    #     'output_bitrate': '2500k',
    # }
    #
    # video = processor.process_full_pipeline(config)
    # processor.export_video(video, "output_full", bitrate='2500k')
    # processor.cleanup()
    
    # =========================================================
    
    # 示例3: 仅变速处理
    print("\n【示例3】仅变速处理\n")
    
    # processor = VideoDeduplicateProcessor("input_video.mp4")
    # video = processor.apply_speed_variation(processor.clip, speed_factor=1.12)
    # processor.export_video(video, "output_speed_only", bitrate='2200k')
    # processor.cleanup()
    
    pass
