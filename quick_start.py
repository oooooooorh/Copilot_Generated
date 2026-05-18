"""
快速开始脚本 - 一键式处理
运行: python quick_start.py
"""

import os
import sys
from pathlib import Path


def print_banner():
    """打印欢迎横幅"""
    print("""
╔════════════════════════════════════════════════════════════╗
║                                                            ║
║          🎬 视频深度去重处理系统 - 快速开始              ║
║                                                            ║
║  完整的视频处理方案                                        ║
║  ✓ 帧级神经处理  ✓ 变速  ✓ 宽高比  ✓ 水印              ║
║                                                            ║
╚════════════════════════════════════════════════════════════╝
    """)


def check_dependencies():
    """检查依赖"""
    print("\n📦 检查依赖...\n")
    
    required_packages = [
        'cv2',
        'numpy',
        'moviepy',
        'PIL',
        'librosa',
        'scipy'
    ]
    
    missing = []
    for package in required_packages:
        try:
            __import__(package)
            print(f"  ✓ {package}")
        except ImportError:
            print(f"  ❌ {package} (缺失)")
            missing.append(package)
    
    if missing:
        print(f"\n⚠️  缺失以下依赖: {', '.join(missing)}")
        print("\n请运行以下命令安装:")
        print(f"  pip install {' '.join(missing)}")
        
        response = input("\n是否现在安装? (y/n): ")
        if response.lower() == 'y':
            os.system(f"pip install {' '.join(missing)}")
        else:
            print("❌ 无法继续，请先安装依赖")
            sys.exit(1)
    else:
        print("\n✓ 所有依赖完整\n")


def show_menu():
    """显示菜单"""
    print("\n" + "="*60)
    print("请选择操作模式:")
    print("="*60)
    print("\n1️⃣  单个视频处理 (推荐新手)")
    print("2️⃣  批量处理文件夹")
    print("3️⃣  生成视频变体 (一个视频产生5个版本)")
    print("4️⃣  打开 GUI 工具")
    print("5️⃣  生成配置文件")
    print("0️⃣  退出")
    print("\n" + "="*60)
    
    choice = input("\n请输入选项 (0-5): ").strip()
    return choice


def mode_single_video():
    """单个视频处理"""
    print("\n" + "="*60)
    print("单个视频处理")
    print("="*60)
    
    video_path = input("\n请输入视频文件路径: ").strip()
    
    if not os.path.exists(video_path):
        print(f"❌ 文件不存在: {video_path}")
        return
    
    print("\n可用预设:")
    presets = ["快速处理", "标准处理", "深度处理", "极致处理", "镜像版本"]
    for i, preset in enumerate(presets, 1):
        print(f"  {i}. {preset}")
    
    preset_choice = input("\n请选择预设 (1-5): ").strip()
    
    try:
        preset_idx = int(preset_choice) - 1
        if 0 <= preset_idx < len(presets):
            preset = presets[preset_idx]
        else:
            print("❌ 选择无效")
            return
    except:
        print("❌ 输入无效")
        return
    
    output_dir = input("\n输出目录 (默认: ./output_processed): ").strip() or "./output_processed"
    
    print(f"\n开始处理...")
    print(f"  输入: {video_path}")
    print(f"  预设: {preset}")
    print(f"  输出: {output_dir}")
    
    try:
        from video_processor_complete import VideoDeduplicateProcessor
        from batch_processor import BatchProcessor
        
        processor = VideoDeduplicateProcessor(video_path, output_dir)
        batch_proc = BatchProcessor()
        config = batch_proc.configs["preset_configs"][preset]
        
        video = processor.process_full_pipeline(config)
        
        filename = os.path.splitext(os.path.basename(video_path))[0]
        output_name = f"{filename}_{preset}"
        
        processor.export_video(video, output_name)
        processor.cleanup()
        
        print(f"\n✓ 处理完成！")
        print(f"输出位置: {output_dir}")
        
    except Exception as e:
        print(f"\n❌ 处理失败: {e}")


def mode_batch_process():
    """批量处理"""
    print("\n" + "="*60)
    print("批量处理文件夹")
    print("="*60)
    
    folder_path = input("\n请输入视频文件夹路径: ").strip()
    
    if not os.path.isdir(folder_path):
        print(f"❌ 文件夹不存在: {folder_path}")
        return
    
    print("\n可用预设:")
    presets = ["快速处理", "标准处理", "深度处理", "极致处理", "镜像版本"]
    for i, preset in enumerate(presets, 1):
        print(f"  {i}. {preset}")
    
    preset_choice = input("\n请选择预设 (1-5): ").strip()
    
    try:
        preset_idx = int(preset_choice) - 1
        if 0 <= preset_idx < len(presets):
            preset = presets[preset_idx]
        else:
            print("❌ 选择无效")
            return
    except:
        print("❌ 输入无效")
        return
    
    output_dir = input("\n输出目录 (默认: ./output_processed): ").strip() or "./output_processed"
    
    print(f"\n开始批量处理...")
    
    try:
        from batch_processor import BatchProcessor
        
        processor = BatchProcessor()
        processor.process_batch(folder_path, preset, output_dir)
        
        print(f"\n✓ 所有处理完成！")
        print(f"输出位置: {output_dir}")
        
    except Exception as e:
        print(f"\n❌ 处理失败: {e}")


def mode_variants():
    """生成变体"""
    print("\n" + "="*60)
    print("生成视频变体 (一个视频产生5个版本)")
    print("="*60)
    
    video_path = input("\n请输入视频文件路径: ").strip()
    
    if not os.path.exists(video_path):
        print(f"❌ 文件不存在: {video_path}")
        return
    
    print(f"\n将为以下预设各生成一个版本:")
    print("  • 快速处理")
    print("  • 标准处理")
    print("  • 深度处理")
    print("  • 镜像版本")
    print("  • 极致处理")
    
    output_dir = input("\n输出目录 (默认: ./output_processed): ").strip() or "./output_processed"
    
    print(f"\n开始生成...")
    
    try:
        from batch_processor import BatchProcessor
        
        processor = BatchProcessor()
        processor.create_preset_variations(video_path, output_count=5)
        
        print(f"\n✓ 所有变体生成完成！")
        print(f"输出位置: {output_dir}")
        
    except Exception as e:
        print(f"\n❌ 生成失败: {e}")


def mode_gui():
    """GUI 模式"""
    print("\n启动 GUI 工具...")
    try:
        import tkinter as tk
        from gui_processor import VideoProcessorGUI
        
        root = tk.Tk()
        gui = VideoProcessorGUI(root)
        root.mainloop()
        
    except Exception as e:
        print(f"❌ GUI 启动失败: {e}")
        print("请使用命令行模式或检查 tkinter 是否已安装")


def mode_config():
    """生成配置"""
    print("\n生成配置文件...")
    
    try:
        from batch_processor import BatchProcessor
        
        processor = BatchProcessor()
        processor.save_default_config()
        
        print("✓ 配置文件已生成: processing_config.json")
        print("您可以编辑此文件来自定义预设和批量任务")
        
    except Exception as e:
        print(f"❌ 生成失败: {e}")


def main():
    """主程序"""
    print_banner()
    
    # 检查依赖
    check_dependencies()
    
    # 主循环
    while True:
        choice = show_menu()
        
        if choice == '1':
            mode_single_video()
        elif choice == '2':
            mode_batch_process()
        elif choice == '3':
            mode_variants()
        elif choice == '4':
            mode_gui()
        elif choice == '5':
            mode_config()
        elif choice == '0':
            print("\n👋 感谢使用！再见！\n")
            break
        else:
            print("\n❌ 选择无效")
        
        if choice != '0':
            input("\n按 Enter 继续...")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 程序已中断")
    except Exception as e:
        print(f"\n❌ 程序错误: {e}")
