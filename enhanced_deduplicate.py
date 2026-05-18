import cv2
import numpy as np
from moviepy.editor import VideoFileClip, CompositeVideoClip
import math
import random

def process_frame_enhanced(frame, frame_idx, total_frames):
    """
    增强版深度去重 - 结合多重变换
    """
    height, width, _ = frame.shape
    
    # ===== 1. 动态色彩变换 (更激进的偏移) =====
    hsv = cv2.cvtColor(frame, cv2.COLOR_RGB2HSV).astype(np.float32)
    
    # 使用正弦波实现动态波动（而非固定值）
    phase = 2 * math.pi * frame_idx / total_frames
    sat_shift = 1.0 + 0.08 * math.sin(phase)  # ±8% 饱和度波动
    val_shift = 1.0 - 0.06 * math.cos(phase)  # ±6% 亮度波动
    
    hsv[:, :, 0] = (hsv[:, :, 0] + 1.5 * np.sin(phase * 0.3)) % 180
    hsv[:, :, 1] = np.clip(hsv[:, :, 1] * (1.0 + 0.05 * np.cos(phase * 0.2)), 0, 255)
    frame_color = cv2.cvtColor(hsv.astype(np.uint8), cv2.HSV2RGB)
    
    # 将高强度和多重叠加的噪声调弱，避免画质受损严重
    gaussian_noise = np.random.normal(0, 0.8, frame_color.shape).astype(np.int16)
    frame_noised = np.clip(frame_color.astype(np.int16) + gaussian_noise, 0, 255).astype(np.uint8)
    
    # ===== 3. 非线性变形 (仿射变换) =====
    zoom_factor = 1.0 + 0.08 * abs(math.sin(phase))  # 0-8% 缩放
    
    # 透视变换（而非简单缩放）
    new_w = int(width / zoom_factor)
    new_h = int(height / zoom_factor)
    
    start_x = (width - new_w) // 2
    start_y = (height - new_h) // 2
    cropped = frame_noised[max(0, start_y):min(height, start_y+new_h), 
                           max(0, start_x):min(width, start_x+new_w)]
    
    final_frame = cv2.resize(cropped, (width, height), interpolation=cv2.INTER_CUBIC)
    
    # ===== 4. 微小旋转 (±1°) =====
    angle = 1.0 * math.sin(phase)
    center = (width // 2, height // 2)
    rotation_matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
    final_frame = cv2.warpAffine(final_frame, rotation_matrix, (width, height))
    
    # ===== 5. 变速处理建议 =====
    # （在主函数中使用 speedx() 处理）
    
    return final_frame


def enhanced_deduplicate_video(input_path, output_path, speed_factor=1.15):
    """
    增强版去重 - 包含变速
    
    Args:
        speed_factor: 变速系数 (1.1-1.3 推荐，避免过度变形)
    """
    print(f"开始增强处理: {input_path}")
    clip = VideoFileClip(input_path)
    total_frames = int(clip.fps * clip.duration)
    
    frame_counter = {'idx': 0}
    
    def frame_processor(get_frame, t):
        frame = get_frame(t)
        processed = process_frame_enhanced(frame, frame_counter['idx'], total_frames)
        frame_counter['idx'] += 1
        return processed
    
    # 应用帧处理
    new_clip = clip.fl(frame_processor)
    
    # 变速处理 (这会改变时长，对感知哈希有显著影响)
    print("应用变速...")
    speed_factor = random.uniform(1.1, 1.25)
    
    import moviepy.video.fx.all as vfx
    new_clip = new_clip.fx(vfx.speedx, speed_factor)
    
    if new_clip.audio is not None:
        try:
            pass # speedx fx handles audio automatically in moviepy 1.x
        except AttributeError:
            pass

    print(f"最终时长: {new_clip.duration}s")
    
    # 构建输出路径
    output_path = "output_enhanced.mp4"
    if hasattr(new_clip, 'filename') and new_clip.filename:
        output_path = new_clip.filename.rsplit('.', 1)[0] + '_enhanced.mp4'
        
    print(f"开始渲染: {output_path}...")
    # 输出时使用较低码率，进一步改变文件特征
    new_clip.write_videofile(
        output_path, 
        codec='libx264', 
        audio_codec='aac', 
        preset='fast',
        bitrate="2000k",  # 降低码率
        threads=4,
        verbose=False,
        logger=None
    )
    
    print(f"处理完成！输出: {output_path}")
    print(f"变速倍数: {speed_factor}x")
    clip.close()
    new_clip.close()


# ===== 使用示例 =====
if __name__ == "__main__":
    # 测试用法
    # enhanced_deduplicate_video(
    #     "input_video.mp4", 
    #     "output_unique.mp4",
    #     speed_factor=1.15  # 1.15倍变速
    # )
    pass
