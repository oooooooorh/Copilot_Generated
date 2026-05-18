"""
安装和问题排除指南
"""

# ===== 快速安装脚本 =====

import subprocess
import sys


def install_dependencies():
    """一键安装所有依赖"""
    
    print("""
╔════════════════════════════════════════════════════════════╗
║             视频处理系统 - 依赖安装                        ║
╚════════════════════════════════════════════════════════════╝
    """)
    
    packages = {
        'opencv-python': 'OpenCV (图像处理)',
        'numpy': 'NumPy (数值计算)',
        'moviepy': 'MoviePy (视频处理)',
        'pillow': 'Pillow (图像处理)',
        'librosa': 'Librosa (音频处理)',
        'soundfile': 'SoundFile (音频IO)',
        'scipy': 'SciPy (科学计算)',
    }
    
    print("\n📦 将要安装以下包:")
    for pkg, desc in packages.items():
        print(f"  • {pkg:20} - {desc}")
    
    response = input("\n确认安装? (y/n): ")
    if response.lower() != 'y':
        print("❌ 已取消")
        return False
    
    print("\n⏳ 正在安装... (可能需要10-30分钟)\n")
    
    failed = []
    for pkg, desc in packages.items():
        print(f"正在安装: {pkg} ({desc})")
        try:
            subprocess.check_call(
                [sys.executable, '-m', 'pip', 'install', '-U', pkg],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            print(f"  ✓ {pkg} 安装成功")
        except:
            print(f"  ❌ {pkg} 安装失败")
            failed.append(pkg)
    
    if failed:
        print(f"\n⚠️  以下包安装失败: {', '.join(failed)}")
        print("请手动运行:")
        print(f"  pip install {' '.join(failed)}")
        return False
    else:
        print("\n✓ 所有依赖安装完成！")
        return True


def verify_installation():
    """验证安装"""
    print("\n" + "="*60)
    print("验证安装")
    print("="*60 + "\n")
    
    packages = ['cv2', 'numpy', 'moviepy', 'PIL', 'librosa', 'scipy']
    all_ok = True
    
    for pkg in packages:
        try:
            __import__(pkg)
            print(f"✓ {pkg}")
        except ImportError:
            print(f"❌ {pkg} (缺失)")
            all_ok = False
    
    if all_ok:
        print("\n✓ 所有依赖验证通过！")
    else:
        print("\n❌ 某些依赖缺失，请重新安装")
    
    return all_ok


# ===== 常见问题排除 =====

def troubleshoot():
    """问题诊断"""
    
    print("""
╔════════════════════════════════════════════════════════════╗
║                   问题诊断和排除                           ║
╚════════════════════════════════════════════════════════════╝
    """)
    
    issues = {
        "1": {
            "name": "导入 moviepy 失败",
            "solution": """
可能是 ffmpeg 未安装

解决方案:
1. 安装 ffmpeg:
   - Windows: choco install ffmpeg (或 conda install ffmpeg)
   - Mac: brew install ffmpeg
   - Linux: sudo apt-get install ffmpeg

2. 如果使用 conda 环境:
   conda install -c conda-forge ffmpeg

3. 验证:
   ffmpeg -version
            """
        },
        "2": {
            "name": "numpy 版本冲突",
            "solution": """
解决方案:
pip install --upgrade numpy opencv-python
            """
        },
        "3": {
            "name": "Pillow/PIL 导入错误",
            "solution": """
解决方案:
pip install --upgrade pillow
            """
        },
        "4": {
            "name": "视频处理速度太慢",
            "solution": """
优化建议:
1. 使用 GPU 加速 (如果可用):
   - 安装 CUDA: https://developer.nvidia.com/cuda-downloads
   - 安装 cuDNN
   - 使用 GPU 编码 (h264_nvenc 等)

2. 降低输入分辨率:
   - 输入 1080p 代替 4K
   
3. 使用更快的编码预设:
   - preset='ultrafast' (质量较差，快速)
   - preset='fast' (推荐)
   - preset='slow' (质量好，慢)

4. 减少处理步骤:
   - 禁用某些功能
   - 使用 speed_factor=1.1 代替 1.2
            """
        },
        "5": {
            "name": "导出失败或无法打开",
            "solution": """
检查清单:
1. 检查输出路径是否存在
2. 确保有写入权限
3. 检查磁盘空间是否充足
4. 查看是否有其他进程占用输出文件
5. 尝试使用不同的输出格式或码率

常见错误:
- "No space left on device" → 磁盘满
- "Permission denied" → 权限不足
- "Invalid codec" → 编码器不支持
            """
        },
        "6": {
            "name": "GUI 无法启动",
            "solution": """
tkinter 缺失

Windows:
- 重新安装 Python 并选中 tcl/tk

Mac:
- brew install python-tk

Linux:
- sudo apt-get install python3-tk

或直接使用命令行:
python quick_start.py
            """
        },
        "7": {
            "name": "音频不同步",
            "solution": """
原因: 变速处理时音视频不同步

解决:
1. 确保启用了 speedx() 同步
2. 检查配置中 speed_factor 设置
3. 尝试使用 librosa 进行高质量变速

代码示例:
video = video.speedx(1.15)
if video.audio:
    video = video.set_audio(
        video.audio.speedx(1.15)
    )
            """
        },
        "8": {
            "name": "内存不足",
            "solution": """
处理大视频时内存溢出

解决:
1. 关闭其他程序释放内存
2. 分割视频为更小的块处理
3. 使用流式处理而非一次性加载
4. 增加虚拟内存

分割处理示例:
from moviepy.editor import VideoFileClip

clip = VideoFileClip("input.mp4")
duration = clip.duration

# 分成4段处理
chunk_duration = duration / 4
for i in range(4):
    start = i * chunk_duration
    end = min((i+1) * chunk_duration, duration)
    subclip = clip.subclipped(start, end)
    # 处理 subclip
            """
        }
    }
    
    print("\n常见问题:")
    for key, issue in issues.items():
        print(f"{key}. {issue['name']}")
    
    choice = input("\n选择问题编号 (1-8, 0=返回): ").strip()
    
    if choice in issues:
        issue = issues[choice]
        print(f"\n【{issue['name']}】")
        print(issue['solution'])
    
    return choice != '0'


# ===== 性能基准 =====

def show_benchmarks():
    """显示性能基准"""
    print("""
╔════════════════════════════════════════════════════════════╗
║                    性能基准参考                            ║
╚════════════════════════════════════════════════════════════╝

机器配置: i5-8400 + GTX1060 + 16GB RAM

【处理时间】(10分钟视频):
  快速处理:    ~5 分钟
  标准处理:   ~15 分钟
  深度处理:   ~25 分钟
  极致处理:   ~40 分钟

【输出文件大小】(1080p):
  码率 2000k:  ~150 MB
  码率 2500k:  ~190 MB
  码率 3000k:  ~230 MB

【内存占用】:
  基础处理:   ~800 MB
  完整处理:  ~1.2 GB
  深度处理:  ~1.5 GB

【推荐配置】:
  最低要求:  CPU i5 + 8GB RAM
  推荐配置:  CPU i7 + 16GB RAM
  高效配置:  CPU i9 + 32GB RAM + GPU

【加速技巧】:
  1. 使用 GPU 编码 (2-5 倍加速)
  2. 减少处理步骤
  3. 降低输入分辨率
  4. 使用 SSD 存储
    """)


# ===== 系统检查 =====

def system_check():
    """系统检查"""
    import platform
    import os
    
    print("""
╔════════════════════════════════════════════════════════════╗
║                    系统信息检查                            ║
╚════════════════════════════════════════════════════════════╝
    """)
    
    print(f"操作系统: {platform.system()} {platform.release()}")
    print(f"Python: {sys.version}")
    print(f"处理器: {platform.processor()}")
    
    # 磁盘空间
    import shutil
    total, used, free = shutil.disk_usage("/")
    print(f"磁盘空间: {free // (1024**3)} GB 可用")
    
    # 依赖检查
    print("\n依赖检查:")
    verify_installation()


# ===== 主菜单 =====

def main():
    """主菜单"""
    while True:
        print("""
╔════════════════════════════════════════════════════════════╗
║             安装和问题排除助手                             ║
╚════════════════════════════════════════════════════════════╝

1. 安装所有依赖 (推荐首先运行)
2. 验证安装
3. 问题诊断和排除
4. 查看性能基准
5. 系统信息检查
0. 退出

        """)
        
        choice = input("请选择 (0-5): ").strip()
        
        if choice == '1':
            install_dependencies()
            verify_installation()
        elif choice == '2':
            verify_installation()
        elif choice == '3':
            while troubleshoot():
                pass
        elif choice == '4':
            show_benchmarks()
        elif choice == '5':
            system_check()
        elif choice == '0':
            print("\n👋 再见！")
            break
        else:
            print("❌ 选择无效")
        
        input("\n按 Enter 继续...")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n程序已中断")
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
