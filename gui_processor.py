"""
简单的 GUI 工具 - 不需要命令行操作
"""

import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import os
import threading
from pathlib import Path
from video_processor_complete import VideoDeduplicateProcessor
from batch_processor import BatchProcessor
import json


class VideoProcessorGUI:
    """图形用户界面"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("🎬 视频深度去重处理系统")
        self.root.geometry("900x700")
        self.root.configure(bg='#f0f0f0')
        
        self.processor = None
        self.is_processing = False
        
        self.setup_ui()
        self.load_presets()
    
    def setup_ui(self):
        """设置用户界面"""
        
        # ===== 标题 =====
        title_frame = tk.Frame(self.root, bg='#2c3e50', height=60)
        title_frame.pack(fill=tk.X)
        
        title_label = tk.Label(
            title_frame,
            text="🎬 视频深度去重处理系统",
            font=('Arial', 20, 'bold'),
            fg='white',
            bg='#2c3e50'
        )
        title_label.pack(pady=10)
        
        # ===== 主容器 =====
        main_frame = tk.Frame(self.root, bg='#f0f0f0')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # ===== 输入文件选择 =====
        input_frame = tk.LabelFrame(
            main_frame,
            text="📁 输入文件",
            font=('Arial', 10, 'bold'),
            bg='#f0f0f0',
            padx=10,
            pady=10
        )
        input_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(input_frame, text="视频文件:", bg='#f0f0f0').pack(side=tk.LEFT)
        self.input_path = tk.StringVar()
        tk.Entry(input_frame, textvariable=self.input_path, width=50).pack(side=tk.LEFT, padx=5)
        tk.Button(
            input_frame,
            text="选择文件",
            command=self.select_file,
            bg='#3498db',
            fg='white'
        ).pack(side=tk.LEFT)
        
        # ===== 预设选择 =====
        preset_frame = tk.LabelFrame(
            main_frame,
            text="⚙️  处理预设",
            font=('Arial', 10, 'bold'),
            bg='#f0f0f0',
            padx=10,
            pady=10
        )
        preset_frame.pack(fill=tk.X, pady=5)
        
        self.preset_var = tk.StringVar(value="标准处理")
        
        preset_buttons_frame = tk.Frame(preset_frame, bg='#f0f0f0')
        preset_buttons_frame.pack(fill=tk.X)
        
        self.presets = ["快速处理", "标准处理", "深度处理", "极致处理", "镜像版本"]
        self.preset_buttons = {}
        
        for preset in self.presets:
            btn = tk.Radiobutton(
                preset_buttons_frame,
                text=preset,
                variable=self.preset_var,
                value=preset,
                font=('Arial', 9),
                bg='#f0f0f0',
                selectcolor='#3498db'
            )
            btn.pack(side=tk.LEFT, padx=5)
            self.preset_buttons[preset] = btn
        
        # 预设描述
        desc_frame = tk.Frame(preset_frame, bg='#ecf0f1', relief=tk.SUNKEN, bd=1)
        desc_frame.pack(fill=tk.X, pady=5)
        
        self.preset_desc = tk.Label(
            desc_frame,
            text="",
            font=('Arial', 9),
            bg='#ecf0f1',
            justify=tk.LEFT,
            wraplength=800
        )
        self.preset_desc.pack(padx=5, pady=5)
        
        for btn in self.preset_buttons.values():
            btn.config(command=self.update_preset_desc)
        
        # ===== 进阶选项 =====
        advanced_frame = tk.LabelFrame(
            main_frame,
            text="🔧 进阶选项",
            font=('Arial', 10, 'bold'),
            bg='#f0f0f0',
            padx=10,
            pady=10
        )
        advanced_frame.pack(fill=tk.X, pady=5)
        
        # 输出码率
        bitrate_frame = tk.Frame(advanced_frame, bg='#f0f0f0')
        bitrate_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(bitrate_frame, text="输出码率:", bg='#f0f0f0').pack(side=tk.LEFT)
        self.bitrate_var = tk.StringVar(value="2500k")
        bitrate_combo = ttk.Combobox(
            bitrate_frame,
            textvariable=self.bitrate_var,
            values=['1500k', '2000k', '2500k', '3000k', '4000k'],
            state='readonly',
            width=10
        )
        bitrate_combo.pack(side=tk.LEFT, padx=5)
        
        # 输出目录
        output_frame = tk.Frame(advanced_frame, bg='#f0f0f0')
        output_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(output_frame, text="输出目录:", bg='#f0f0f0').pack(side=tk.LEFT)
        self.output_path = tk.StringVar(value="./output_processed")
        tk.Entry(output_frame, textvariable=self.output_path, width=50).pack(side=tk.LEFT, padx=5)
        tk.Button(
            output_frame,
            text="选择",
            command=self.select_output_dir,
            bg='#27ae60',
            fg='white'
        ).pack(side=tk.LEFT)
        
        # ===== 处理日志 =====
        log_frame = tk.LabelFrame(
            main_frame,
            text="📋 处理日志",
            font=('Arial', 10, 'bold'),
            bg='#f0f0f0',
            padx=10,
            pady=10
        )
        log_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # 滚动条
        scrollbar = tk.Scrollbar(log_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.log_text = tk.Text(
            log_frame,
            height=10,
            bg='#2c3e50',
            fg='#ecf0f1',
            font=('Courier', 9),
            yscrollcommand=scrollbar.set
        )
        self.log_text.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.log_text.yview)
        
        # ===== 按钮 =====
        button_frame = tk.Frame(self.root, bg='#f0f0f0')
        button_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.process_btn = tk.Button(
            button_frame,
            text="🎬 开始处理",
            command=self.start_processing,
            font=('Arial', 12, 'bold'),
            bg='#e74c3c',
            fg='white',
            height=2,
            cursor='hand2'
        )
        self.process_btn.pack(side=tk.LEFT, padx=5, expand=True, fill=tk.X)
        
        tk.Button(
            button_frame,
            text="📂 打开输出文件夹",
            command=self.open_output_dir,
            font=('Arial', 10),
            bg='#3498db',
            fg='white',
            height=2
        ).pack(side=tk.LEFT, padx=5, expand=True, fill=tk.X)
        
        tk.Button(
            button_frame,
            text="❌ 退出",
            command=self.root.quit,
            font=('Arial', 10),
            bg='#95a5a6',
            fg='white',
            height=2
        ).pack(side=tk.LEFT, padx=5, expand=True, fill=tk.X)
        
        self.log("✓ 应用启动就绪")
    
    def load_presets(self):
        """加载预设信息"""
        self.preset_info = {
            "快速处理": "基础处理 | 1.12x变速 | 暖色调 | 快速导出\n适合：快速发布、测试",
            "标准处理": "完整处理 | 1.15x变速 | 电影感 | 水印保护\n适合：常规内容分发",
            "深度处理": "深度处理 | 1.18x变速 | 复古调 | 翻转+重组\n适合：高价值内容保护",
            "极致处理": "极致处理 | 1.25x变速 | 4:5比例 | 多重变换\n适合：多平台分发",
            "镜像版本": "镜像翻转 | 1.12x变速 | 冷色调 | 独特版本\n适合：同内容多版本",
        }
    
    def update_preset_desc(self):
        """更新预设描述"""
        preset = self.preset_var.get()
        desc = self.preset_info.get(preset, "")
        self.preset_desc.config(text=desc)
    
    def log(self, message):
        """添加日志"""
        self.log_text.insert(tk.END, f"{message}\n")
        self.log_text.see(tk.END)
        self.root.update()
    
    def select_file(self):
        """选择输入文件"""
        file_path = filedialog.askopenfilename(
            title="选择视频文件",
            filetypes=[
                ("视频文件", "*.mp4 *.avi *.mov *.mkv"),
                ("MP4", "*.mp4"),
                ("所有文件", "*.*")
            ]
        )
        if file_path:
            self.input_path.set(file_path)
            self.log(f"✓ 已选择: {os.path.basename(file_path)}")
    
    def select_output_dir(self):
        """选择输出目录"""
        dir_path = filedialog.askdirectory(title="选择输出目录")
        if dir_path:
            self.output_path.set(dir_path)
            self.log(f"✓ 输出目录: {dir_path}")
    
    def open_output_dir(self):
        """打开输出文件夹"""
        output_dir = self.output_path.get()
        if os.path.exists(output_dir):
            os.startfile(output_dir)
        else:
            messagebox.showwarning("警告", f"目录不存在: {output_dir}")
    
    def start_processing(self):
        """开始处理"""
        if self.is_processing:
            messagebox.showwarning("警告", "正在处理中，请稍候...")
            return
        
        input_path = self.input_path.get()
        if not input_path:
            messagebox.showerror("错误", "请先选择输入视频")
            return
        
        if not os.path.exists(input_path):
            messagebox.showerror("错误", "视频文件不存在")
            return
        
        # 在后台线程中处理
        thread = threading.Thread(target=self._process_video, args=(input_path,))
        thread.start()
    
    def _process_video(self, input_path):
        """后台处理视频"""
        try:
            self.is_processing = True
            self.process_btn.config(state=tk.DISABLED)
            
            output_dir = self.output_path.get()
            preset = self.preset_var.get()
            bitrate = self.bitrate_var.get()
            
            self.log(f"\n{'='*50}")
            self.log(f"开始处理: {os.path.basename(input_path)}")
            self.log(f"预设: {preset}")
            self.log(f"输出: {output_dir}")
            self.log(f"码率: {bitrate}")
            self.log(f"{'='*50}\n")
            
            # 创建处理器
            processor = VideoDeduplicateProcessor(input_path, output_dir)
            
            # 获取预设配置
            batch_proc = BatchProcessor()
            config = batch_proc.configs["preset_configs"][preset]
            
            # 处理
            self.log("正在处理视频帧...")
            video = processor.process_full_pipeline(config)
            
            # 导出
            filename = os.path.splitext(os.path.basename(input_path))[0]
            output_name = f"{filename}_{preset}"
            
            self.log("正在导出...")
            output_path = processor.export_video(video, output_name, bitrate=bitrate)
            processor.cleanup()
            
            self.log(f"\n✓ 处理完成！")
            self.log(f"输出文件: {os.path.basename(output_path)}")
            
            messagebox.showinfo(
                "✓ 成功",
                f"视频处理完成！\n\n输出: {output_path}"
            )
            
        except Exception as e:
            self.log(f"\n❌ 处理失败: {str(e)}")
            messagebox.showerror("❌ 错误", f"处理失败:\n\n{str(e)}")
        
        finally:
            self.is_processing = False
            self.process_btn.config(state=tk.NORMAL)


def main():
    root = tk.Tk()
    gui = VideoProcessorGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
