import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading
import time
from scanner import PortScanner

class PortScannerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("内网端口扫描器")
        self.root.geometry("700x500")
        self.root.resizable(True, True)
        
        self.scanner = PortScanner()
        self.scanner.set_progress_callback(self.update_progress)
        
        self.scan_thread = None
        
        self.create_widgets()
    
    def create_widgets(self):
        # 创建主框架
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 输入区域
        input_frame = ttk.LabelFrame(main_frame, text="扫描设置", padding="10")
        input_frame.pack(fill=tk.X, pady=5)
        
        # IP范围
        ttk.Label(input_frame, text="IP范围:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        self.ip_entry = ttk.Entry(input_frame, width=30)
        self.ip_entry.grid(row=0, column=1, sticky=tk.W, padx=5, pady=5)
        self.ip_entry.insert(0, "192.168.1.1-10")
        
        # 端口范围
        ttk.Label(input_frame, text="端口范围:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        self.port_entry = ttk.Entry(input_frame, width=30)
        self.port_entry.grid(row=1, column=1, sticky=tk.W, padx=5, pady=5)
        self.port_entry.insert(0, "1-1000")
        
        # 扫描类型
        ttk.Label(input_frame, text="扫描类型:").grid(row=2, column=0, sticky=tk.W, padx=5, pady=5)
        self.scan_type = tk.StringVar(value="tcp")
        ttk.Combobox(input_frame, textvariable=self.scan_type, values=["tcp"], width=27).grid(row=2, column=1, sticky=tk.W, padx=5, pady=5)
        
        # 线程数
        ttk.Label(input_frame, text="线程数:").grid(row=3, column=0, sticky=tk.W, padx=5, pady=5)
        self.thread_var = tk.StringVar(value="50")
        ttk.Entry(input_frame, textvariable=self.thread_var, width=30).grid(row=3, column=1, sticky=tk.W, padx=5, pady=5)
        
        # 按钮区域
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        self.scan_button = ttk.Button(button_frame, text="开始扫描", command=self.start_scan)
        self.scan_button.pack(side=tk.LEFT, padx=5)
        
        self.stop_button = ttk.Button(button_frame, text="停止扫描", command=self.stop_scan, state=tk.DISABLED)
        self.stop_button.pack(side=tk.LEFT, padx=5)
        
        # 进度条
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(main_frame, variable=self.progress_var, maximum=100)
        self.progress_bar.pack(fill=tk.X, pady=5)
        
        # 结果区域
        result_frame = ttk.LabelFrame(main_frame, text="扫描结果", padding="10")
        result_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.result_text = scrolledtext.ScrolledText(result_frame, height=15)
        self.result_text.pack(fill=tk.BOTH, expand=True)
        self.result_text.config(state=tk.DISABLED)
    
    def start_scan(self):
        ip_range = self.ip_entry.get()
        port_range = self.port_entry.get()
        scan_type = self.scan_type.get()
        
        try:
            thread_count = int(self.thread_var.get())
        except:
            messagebox.showerror("错误", "线程数必须是整数")
            return
        
        if not ip_range or not port_range:
            messagebox.showerror("错误", "请输入IP范围和端口范围")
            return
        
        # 清空之前的结果
        self.result_text.config(state=tk.NORMAL)
        self.result_text.delete(1.0, tk.END)
        self.result_text.config(state=tk.DISABLED)
        
        # 重置进度条
        self.progress_var.set(0)
        
        # 禁用开始按钮，启用停止按钮
        self.scan_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.NORMAL)
        
        # 启动扫描线程
        self.scan_thread = threading.Thread(target=self.scan_thread_func, args=(ip_range, port_range, scan_type, thread_count))
        self.scan_thread.daemon = True
        self.scan_thread.start()
    
    def scan_thread_func(self, ip_range, port_range, scan_type, thread_count):
        self.append_result(f"开始扫描 {ip_range} 的端口 {port_range}...")
        start_time = time.time()
        
        open_ports = self.scanner.scan(ip_range, port_range, scan_type, thread_count)
        
        end_time = time.time()
        elapsed_time = end_time - start_time
        
        if open_ports:
            self.append_result(f"\n扫描完成，共发现 {len(open_ports)} 个开放端口:")
            for ip, port, service in open_ports:
                self.append_result(f"{ip}:{port} - {service}")
        else:
            self.append_result("\n扫描完成，未发现开放端口")
        
        self.append_result(f"\n扫描耗时: {elapsed_time:.2f} 秒")
        
        # 启用开始按钮，禁用停止按钮
        self.scan_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)
    
    def stop_scan(self):
        self.scanner.stop_scan()
        self.append_result("\n扫描已停止")
        self.scan_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)
    
    def update_progress(self, progress):
        self.progress_var.set(progress)
        self.root.update_idletasks()
    
    def append_result(self, text):
        self.result_text.config(state=tk.NORMAL)
        self.result_text.insert(tk.END, text + "\n")
        self.result_text.see(tk.END)
        self.result_text.config(state=tk.DISABLED)
        self.root.update_idletasks()

if __name__ == "__main__":
    import time
    root = tk.Tk()
    app = PortScannerGUI(root)
    root.mainloop()