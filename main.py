import sys
import subprocess
import re
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QTableWidget, QTableWidgetItem, QLineEdit, QPushButton, 
                             QLabel, QMessageBox, QHeaderView, QTabWidget, QComboBox,
                             QGroupBox, QProgressBar)
from PyQt5.QtCore import Qt, QThread, pyqtSignal
from PyQt5.QtGui import QFont, QColor

class PortScannerThread(QThread):
    """端口扫描线程"""
    finished_signal = pyqtSignal(list)
    error_signal = pyqtSignal(str)
    
    def __init__(self, port=None):
        super().__init__()
        self.port = port
    
    def run(self):
        try:
            # 根据是否有端口号选择命令
            if self.port:
                # 模拟: netstat -ano | findstr :端口
                cmd = f"netstat -ano | findstr :{self.port}"
            else:
                # 扫描所有端口
                cmd = "netstat -ano"
            
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding='gbk')
            
            if result.returncode != 0:
                if self.port:
                    self.error_signal.emit(f"未找到端口 {self.port} 的连接")
                else:
                    self.error_signal.emit(f"命令执行失败: {result.stderr}")
                return
            
            ports = self.parse_netstat(result.stdout)
            self.finished_signal.emit(ports)
            
        except Exception as e:
            self.error_signal.emit(f"扫描出错: {str(e)}")
    
    def parse_netstat(self, output):
        """解析netstat输出"""
        ports = []
        lines = output.split('\n')
        
        for line in lines:
            # 匹配TCP/UDP行
            if line.strip() and ('TCP' in line or 'UDP' in line):
                parts = line.split()
                if len(parts) >= 5:
                    protocol = parts[0]
                    local_addr = parts[1]
                    foreign_addr = parts[2]
                    state = parts[3] if protocol == 'TCP' else 'N/A'
                    pid = parts[4] if protocol == 'TCP' else parts[3]
                    
                    # 提取端口号
                    port_match = re.search(r':(\d+)$', local_addr)
                    port = port_match.group(1) if port_match else 'N/A'
                    
                    # 获取进程名
                    process_name = self.get_process_name(pid)
                    
                    ports.append({
                        'protocol': protocol,
                        'local_addr': local_addr,
                        'port': port,
                        'state': state,
                        'pid': pid,
                        'process_name': process_name,
                        'foreign_addr': foreign_addr
                    })
        
        return ports
    
    def get_process_name(self, pid):
        """通过PID获取进程名"""
        try:
            if pid == '-' or pid == 'N/A':
                return 'N/A'
            
            cmd = f"tasklist /FI \"PID eq {pid}\" /FO CSV"
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding='gbk')
            
            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')
                if len(lines) >= 2:
                    # 解析CSV格式
                    match = re.search(r'"([^"]+)"', lines[1])
                    if match:
                        return match.group(1)
            
            return 'Unknown'
        except:
            return 'Unknown'

class ProcessKillerThread(QThread):
    """进程终止线程"""
    finished_signal = pyqtSignal(bool, str)
    
    def __init__(self, pid):
        super().__init__()
        self.pid = pid
    
    def run(self):
        try:
            if not self.pid or self.pid == '-' or self.pid == 'N/A':
                self.finished_signal.emit(False, "无效的PID")
                return
            
            # 使用taskkill终止进程 - 模拟 taskkill /F /PID xxxx
            cmd = f"taskkill /F /PID {self.pid}"
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding='gbk')
            
            if result.returncode == 0:
                self.finished_signal.emit(True, f"进程 {self.pid} 已成功终止")
            else:
                self.finished_signal.emit(False, f"终止失败: {result.stderr}")
                
        except Exception as e:
            self.finished_signal.emit(False, f"操作出错: {str(e)}")

class PortManagerApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ports_data = []
        self.filtered_data = []
        self.init_ui()
        
    def init_ui(self):
        self.setWindowTitle("端口管理器 - Windows")
        self.setGeometry(100, 100, 1200, 700)
        
        # 设置样式
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f5f5f5;
            }
            QGroupBox {
                font-weight: bold;
                border: 1px solid #ccc;
                border-radius: 4px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
            QLineEdit {
                padding: 6px;
                border: 1px solid #ccc;
                border-radius: 3px;
                font-size: 12px;
            }
            QPushButton {
                background-color: #0078d7;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
                min-width: 80px;
            }
            QPushButton:hover {
                background-color: #106ebe;
            }
            QPushButton:disabled {
                background-color: #a19f9d;
            }
            QPushButton#danger {
                background-color: #d13438;
            }
            QPushButton#danger:hover {
                background-color: #a52a2a;
            }
            QTableWidget {
                background-color: white;
                border: 1px solid #ccc;
                gridline-color: #e0e0e0;
                font-size: 12px;
                selection-background-color: #e1f0ff;
                selection-color: black;
            }
            QHeaderView::section {
                background-color: #e1f0ff;
                padding: 4px;
                border: 1px solid #ccc;
                font-weight: bold;
            }
            QProgressBar {
                border: 1px solid #ccc;
                border-radius: 3px;
                text-align: center;
            }
            QProgressBar::chunk {
                background-color: #0078d7;
            }
        """)
        
        # 主窗口布局
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        
        # 标题
        title_label = QLabel("端口管理器")
        title_label.setFont(QFont("Arial", 16, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("color: #0078d7; margin: 10px;")
        main_layout.addWidget(title_label)
        
        # 控制面板
        control_group = QGroupBox("控制面板")
        control_layout = QHBoxLayout(control_group)
        
        # 端口查询框
        self.port_input = QLineEdit()
        self.port_input.setPlaceholderText("输入端口号查询 (如: 8080)")
        control_layout.addWidget(self.port_input, 1)
        
        # 查询按钮
        self.query_btn = QPushButton("查询端口")
        self.query_btn.clicked.connect(self.query_port)
        control_layout.addWidget(self.query_btn)
        
        # 搜索框
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("搜索端口、进程名、PID...")
        self.search_input.textChanged.connect(self.filter_ports)
        control_layout.addWidget(self.search_input, 1)
        
        # 刷新按钮
        self.refresh_btn = QPushButton("刷新端口")
        self.refresh_btn.clicked.connect(self.scan_ports)
        control_layout.addWidget(self.refresh_btn)
        
        # 终止按钮
        self.kill_btn = QPushButton("终止选中进程")
        self.kill_btn.setObjectName("danger")
        self.kill_btn.setEnabled(False)
        self.kill_btn.clicked.connect(self.kill_selected_process)
        control_layout.addWidget(self.kill_btn)
        
        main_layout.addWidget(control_group)
        
        # 状态栏
        self.status_label = QLabel("就绪")
        self.status_label.setStyleSheet("padding: 5px; background-color: #f0f0f0; border-radius: 3px;")
        main_layout.addWidget(self.status_label)
        
        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        main_layout.addWidget(self.progress_bar)
        
        # 表格区域
        table_group = QGroupBox("端口列表")
        table_layout = QVBoxLayout(table_group)
        
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            "协议", "本地地址", "端口", "状态", "PID", "进程名", "远程地址"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.cellClicked.connect(self.on_cell_clicked)
        self.table.cellDoubleClicked.connect(self.on_cell_double_clicked)
        
        table_layout.addWidget(self.table)
        main_layout.addWidget(table_group)
        
        # 底部信息
        info_layout = QHBoxLayout()
        self.info_label = QLabel("提示: 双击行可快速终止进程")
        self.info_label.setStyleSheet("color: #666; font-size: 11px;")
        info_layout.addWidget(self.info_label)
        
        self.count_label = QLabel("记录数: 0")
        self.count_label.setStyleSheet("font-weight: bold;")
        info_layout.addWidget(self.count_label)
        info_layout.addStretch()
        
        main_layout.addLayout(info_layout)
        
        # 初始化数据
        self.ports_data = []
        self.filtered_data = []
        
    def scan_ports(self):
        """扫描所有端口"""
        self.port_input.clear()
        self.search_input.clear()
        self.status_label.setText("正在扫描所有端口...")
        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, 0)
        self.refresh_btn.setEnabled(False)
        
        self.scanner_thread = PortScannerThread()
        self.scanner_thread.finished_signal.connect(self.on_scan_finished)
        self.scanner_thread.error_signal.connect(self.on_scan_error)
        self.scanner_thread.start()
    
    def query_port(self):
        """查询特定端口"""
        port = self.port_input.text().strip()
        if not port:
            QMessageBox.warning(self, "警告", "请输入要查询的端口号")
            return
        
        if not port.isdigit():
            QMessageBox.warning(self, "警告", "端口号必须是数字")
            return
        
        self.status_label.setText(f"正在查询端口 {port}...")
        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, 0)
        self.refresh_btn.setEnabled(False)
        self.search_input.clear()
        
        self.scanner_thread = PortScannerThread(port)
        self.scanner_thread.finished_signal.connect(self.on_scan_finished)
        self.scanner_thread.error_signal.connect(self.on_scan_error)
        self.scanner_thread.start()
    
    def on_scan_finished(self, ports):
        """扫描完成"""
        self.ports_data = ports
        self.filtered_data = ports
        self.update_table()
        
        # 根据查询类型显示不同状态信息
        if self.port_input.text().strip():
            self.status_label.setText(f"查询完成，找到 {len(ports)} 个端口连接")
        else:
            self.status_label.setText(f"扫描完成，找到 {len(ports)} 个端口")
        
        self.progress_bar.setVisible(False)
        self.refresh_btn.setEnabled(True)
    
    def on_scan_error(self, error_msg):
        """扫描错误"""
        self.status_label.setText(f"扫描失败: {error_msg}")
        self.progress_bar.setVisible(False)
        self.refresh_btn.setEnabled(True)
        QMessageBox.critical(self, "错误", error_msg)
    
    def filter_ports(self):
        """过滤端口"""
        search_text = self.search_input.text().strip().lower()
        
        if not search_text:
            self.filtered_data = self.ports_data
        else:
            self.filtered_data = [
                port for port in self.ports_data
                if (search_text in port['port'].lower() or
                    search_text in port['process_name'].lower() or
                    search_text in port['pid'].lower() or
                    search_text in port['protocol'].lower() or
                    search_text in port['local_addr'].lower())
            ]
        
        self.update_table()
    
    def update_table(self):
        """更新表格"""
        self.table.setRowCount(len(self.filtered_data))
        
        for row, port in enumerate(self.filtered_data):
            self.table.setItem(row, 0, QTableWidgetItem(port['protocol']))
            self.table.setItem(row, 1, QTableWidgetItem(port['local_addr']))
            self.table.setItem(row, 2, QTableWidgetItem(port['port']))
            
            # 状态列 - 特殊颜色标记
            state_item = QTableWidgetItem(port['state'])
            if port['state'] in ['LISTENING', 'ESTABLISHED']:
                state_item.setBackground(QColor('#e8f5e9'))
            elif port['state'] in ['TIME_WAIT', 'CLOSE_WAIT']:
                state_item.setBackground(QColor('#fff3e0'))
            self.table.setItem(row, 3, state_item)
            
            self.table.setItem(row, 4, QTableWidgetItem(port['pid']))
            
            # 进程名列
            process_item = QTableWidgetItem(port['process_name'])
            if port['process_name'] not in ['N/A', 'Unknown']:
                process_item.setBackground(QColor('#e3f2fd'))
            self.table.setItem(row, 5, process_item)
            
            self.table.setItem(row, 6, QTableWidgetItem(port['foreign_addr']))
        
        self.count_label.setText(f"记录数: {len(self.filtered_data)}")
        self.kill_btn.setEnabled(False)
    
    def on_cell_clicked(self, row, column):
        """单元格点击"""
        selected_items = self.table.selectedItems()
        if selected_items:
            self.kill_btn.setEnabled(True)
    
    def on_cell_double_clicked(self, row, column):
        """单元格双击 - 快速终止进程"""
        self.kill_selected_process()
    
    def kill_selected_process(self):
        """终止选中的进程"""
        selected_row = self.table.currentRow()
        if selected_row < 0:
            return
        
        port_info = self.filtered_data[selected_row]
        pid = port_info['pid']
        process_name = port_info['process_name']
        
        if pid in ['-', 'N/A', 'Unknown']:
            QMessageBox.warning(self, "警告", "无法终止此进程（无效的PID）")
            return
        
        reply = QMessageBox.question(
            self, "确认终止",
            f"确定要终止进程吗？\n\nPID: {pid}\n进程名: {process_name}\n\n此操作将强制终止进程！",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.status_label.setText(f"正在终止进程 {pid}...")
            self.progress_bar.setVisible(True)
            self.kill_btn.setEnabled(False)
            self.refresh_btn.setEnabled(False)
            
            self.killer_thread = ProcessKillerThread(pid)
            self.killer_thread.finished_signal.connect(self.on_kill_finished)
            self.killer_thread.start()
    
    def on_kill_finished(self, success, message):
        """终止完成"""
        self.progress_bar.setVisible(False)
        self.refresh_btn.setEnabled(True)
        
        if success:
            QMessageBox.information(self, "成功", message)
            self.status_label.setText(message)
            # 刷新端口列表
            self.scan_ports()
        else:
            QMessageBox.critical(self, "失败", message)
            self.status_label.setText(f"终止失败: {message}")
            self.kill_btn.setEnabled(True)
    
    def closeEvent(self, event):
        """关闭事件"""
        # 停止所有线程
        if hasattr(self, 'scanner_thread') and self.scanner_thread.isRunning():
            self.scanner_thread.terminate()
        if hasattr(self, 'killer_thread') and self.killer_thread.isRunning():
            self.killer_thread.terminate()
        event.accept()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    
    # 设置应用信息
    app.setApplicationName("端口管理器")
    app.setApplicationVersion("1.0.0")
    
    window = PortManagerApp()
    window.show()
    
    sys.exit(app.exec_())
