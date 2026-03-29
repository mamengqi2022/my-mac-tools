import socket
import threading
import time
from concurrent.futures import ThreadPoolExecutor

class PortScanner:
    def __init__(self):
        self.open_ports = []
        self.scan_results = []
        self.is_scanning = False
        self.total_ports = 0
        self.scanned_ports = 0
        self.progress_callback = None
        
    def set_progress_callback(self, callback):
        self.progress_callback = callback
    
    def scan_port(self, ip, port, timeout=1):
        if not self.is_scanning:
            return False
        
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(timeout)
            result = sock.connect_ex((ip, port))
            sock.close()
            
            if result == 0:
                service = self.get_service(port)
                return True, port, service
            return False, port, None
        except Exception:
            return False, port, None
    
    def get_service(self, port):
        try:
            return socket.getservbyport(port)
        except:
            return "Unknown"
    
    def scan(self, ip_range, port_range, scan_type="tcp", thread_count=50):
        self.open_ports = []
        self.scan_results = []
        self.is_scanning = True
        self.scanned_ports = 0
        
        # 解析IP范围
        ips = self.parse_ip_range(ip_range)
        # 解析端口范围
        ports = self.parse_port_range(port_range)
        
        self.total_ports = len(ips) * len(ports)
        
        # 使用线程池进行扫描
        with ThreadPoolExecutor(max_workers=thread_count) as executor:
            futures = []
            for ip in ips:
                for port in ports:
                    if not self.is_scanning:
                        break
                    futures.append(executor.submit(self.scan_port, ip, port))
            
            for future in futures:
                if not self.is_scanning:
                    break
                try:
                    is_open, port, service = future.result()
                    self.scanned_ports += 1
                    if is_open:
                        self.open_ports.append((ip, port, service))
                        self.scan_results.append(f"{ip}:{port} - {service}")
                    if self.progress_callback:
                        progress = (self.scanned_ports / self.total_ports) * 100
                        self.progress_callback(progress)
                except Exception:
                    pass
        
        self.is_scanning = False
        return self.open_ports
    
    def stop_scan(self):
        self.is_scanning = False
    
    def parse_ip_range(self, ip_range):
        ips = []
        if '-' in ip_range:
            # 处理IP范围，如 192.168.1.1-10
            parts = ip_range.split('.')
            if len(parts) == 4:
                prefix = '.'.join(parts[:3])
                start, end = parts[3].split('-')
                try:
                    start = int(start)
                    end = int(end)
                    for i in range(start, end + 1):
                        ips.append(f"{prefix}.{i}")
                except:
                    pass
        else:
            # 单个IP
            ips.append(ip_range)
        return ips
    
    def parse_port_range(self, port_range):
        ports = []
        if '-' in port_range:
            # 处理端口范围，如 1-1000
            start, end = port_range.split('-')
            try:
                start = int(start)
                end = int(end)
                for port in range(start, end + 1):
                    ports.append(port)
            except:
                pass
        else:
            # 单个端口
            try:
                ports.append(int(port_range))
            except:
                pass
        return ports