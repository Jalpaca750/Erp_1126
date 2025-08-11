import os
import time
import logging
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
import winreg
import sys
import urllib.parse
import html

# 配置日志（记录服务器运行状态和访问日志）
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    filename="server.log"
)

# 共享目录（请修改为你的实际文件路径）
SHARE_DIR = Path(r"F:\项目文件\项目文件\Erp_1126\数据集合").absolute()

# 服务器端口（可修改为其他未被占用的端口，如8080）
SERVER_PORT = 8000

# 服务器IP（保持0.0.0.0表示监听所有网络接口）
SERVER_HOST = "0.0.0.0"


# 自定义请求处理器，添加日志记录功能
class LoggingHandler(SimpleHTTPRequestHandler):
    def log_request(self, code='-', size='-'):
        """记录每一次请求的路径和状态码"""
        logging.info(f"[请求] {self.client_address[0]}: {self.path} - 状态码: {code}")

    def log_error(self, format, *args):
        """记录错误信息"""
        logging.error(f"[错误] {format % args}")


# 自定义请求处理器，添加文件修改时间显示和排序功能
class EnhancedHandler(LoggingHandler):
    def list_directory(self, path):
        """重写目录列表显示，按修改时间排序并显示中文日期格式"""
        try:
            # 获取目录内容
            entries = os.scandir(path)

            # 分别处理目录和文件
            dirs = []
            files = []

            for entry in entries:
                try:
                    # 获取文件/目录信息
                    stat = entry.stat()
                    mtime = stat.st_mtime

                    if entry.is_dir():
                        dirs.append((entry.name, mtime))
                    else:
                        files.append((entry.name, mtime))
                except Exception as e:
                    logging.error(f"获取文件信息失败: {entry.name}, 错误: {str(e)}")

            # 按修改时间排序，最新的在最上面
            dirs.sort(key=lambda x: x[1], reverse=True)
            files.sort(key=lambda x: x[1], reverse=True)

        except OSError as e:
            self.send_error(404, f"Not Found: {str(e)}")
            return None

        # 生成HTML响应
        r = []
        try:
            displaypath = urllib.parse.unquote(self.path, errors='surrogatepass')
        except UnicodeDecodeError:
            displaypath = urllib.parse.unquote(path)
        displaypath = html.escape(displaypath)
        enc = sys.getfilesystemencoding()
        title = f"目录列表: {displaypath}"

        # 添加样式
        r.append('<!DOCTYPE HTML PUBLIC "-//W3C//DTD HTML 4.01//EN"')
        r.append('"http://www.w3.org/TR/html4/strict.dtd">')
        r.append('<html>\n<head>')
        r.append(f'<meta http-equiv="Content-Type" content="text/html; charset={enc}">')
        r.append(f'<title>{title}</title>')
        r.append('<style>')
        r.append('  body { font-family: Arial, sans-serif; max-width: 1000px; margin: 0 auto; padding: 20px; }')
        r.append('  h1 { color: #333; }')
        r.append('  table { width: 100%; border-collapse: collapse; }')
        r.append('  th { background-color: #f2f2f2; text-align: left; padding: 8px; }')
        r.append('  td { padding: 8px; border-bottom: 1px solid #ddd; }')
        r.append('  tr:hover { background-color: #f5f5f5; }')
        r.append('  .dir { font-weight: bold; }')
        r.append('  .file { color: #555; }')
        r.append('  .date { white-space: nowrap; }')
        r.append('</style>')
        r.append('</head>')
        r.append('<body>')
        r.append(f'<h1>{title}</h1>')
        r.append('<hr>')

        # 添加导航链接
        r.append('<p><a href="..">返回上级目录</a></p>')

        # 创建表格
        r.append('<table>')
        r.append('<tr><th>名称</th><th>修改日期</th></tr>')

        # 添加返回上级目录行
        if self.path != '/':
            r.append('<tr><td class="dir"><a href="..">..</a></td><td>-</td></tr>')

        # 添加目录行
        for name, mtime in dirs:
            displayname = html.escape(name + "/", quote=False)
            linkname = urllib.parse.quote(name + "/", errors='surrogatepass')
            # 格式化时间为中文年月日
            formatted_time = time.strftime("%Y年%m月%d日 %H:%M", time.localtime(mtime))
            r.append(
                f'<tr><td class="dir"><a href="{linkname}">{displayname}</a></td><td class="date">{formatted_time}</td></tr>')

        # 添加文件行
        for name, mtime in files:
            displayname = html.escape(name, quote=False)
            linkname = urllib.parse.quote(name, errors='surrogatepass')
            # 格式化时间为中文年月日
            formatted_time = time.strftime("%Y年%m月%d日 %H:%M", time.localtime(mtime))
            r.append(
                f'<tr><td class="file"><a href="{linkname}">{displayname}</a></td><td class="date">{formatted_time}</td></tr>')

        r.append('</table>')
        r.append('<hr>')
        r.append(f'<p>共享目录: {str(SHARE_DIR)}</p>')
        r.append('</body></html>')

        # 发送响应
        encoded = '\n'.join(r).encode(enc, 'surrogateescape')
        self.send_response(200)
        self.send_header("Content-type", f"text/html; charset={enc}")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)
        return True

    def translate_path(self, path):
        """重写路径转换方法，确保路径正确解析"""
        # 调用父类的方法获取基础路径
        path = super().translate_path(path)

        # 确保路径在共享目录内，防止目录遍历攻击
        share_dir = str(SHARE_DIR)

        # 规范化路径并转换为小写进行比较，解决Windows下路径问题
        norm_path = os.path.normpath(path).lower()
        norm_share = os.path.normpath(share_dir).lower()

        if not norm_path.startswith(norm_share):
            self.send_error(403, "Forbidden: Access is denied")
            return False

        return path

    def do_GET(self):
        """处理GET请求，确保正确处理文件和目录"""
        path = self.translate_path(self.path)

        # 检查路径是否有效
        if not path:
            return

        # 检查文件/目录是否存在
        try:
            stat = os.stat(path)
        except OSError:
            self.send_error(404, "Not Found: The requested file does not exist")
            return

        # 如果是目录，调用list_directory
        if os.path.isdir(path):
            if not self.path.endswith('/'):
                # 重定向到带斜杠的路径
                self.send_response(301)
                self.send_header("Location", self.path + "/")
                self.end_headers()
                return
            return self.list_directory(path)

        # 如果是文件，发送文件内容
        try:
            f = open(path, 'rb')
        except OSError as e:
            self.send_error(403, f"Forbidden: {str(e)}")
            return

        try:
            # 获取文件大小
            fs = os.fstat(f.fileno())

            # 发送响应
            self.send_response(200)
            self.send_header("Content-type", self.guess_type(path))
            self.send_header("Content-Length", str(fs[6]))
            self.send_header("Last-Modified", self.date_time_string(fs.st_mtime))
            self.end_headers()

            # 复制文件内容到响应
            self.copyfile(f, self.wfile)
        finally:
            f.close()


# 配置Windows开机自启功能
def setup_startup(script_path):
    """
    将脚本添加到Windows启动目录，实现开机自启
    支持两种方式：pywin32创建快捷方式 或 批处理文件
    """
    try:
        # 获取Windows启动目录路径
        startup_dir = os.path.join(
            os.environ['APPDATA'],
            'Microsoft', 'Windows', 'Start Menu', 'Programs', 'Startup'
        )
        logging.info(f"启动目录: {startup_dir}")

        # 尝试使用pywin32创建快捷方式（推荐方案，界面更整洁）
        try:
            import win32com.client
            shell = win32com.client.Dispatch("WScript.Shell")
            shortcut_path = os.path.join(startup_dir, "文件共享服务器.lnk")
            shortcut = shell.CreateShortCut(shortcut_path)
            shortcut.TargetPath = script_path
            shortcut.WorkingDirectory = str(SHARE_DIR)
            shortcut.Description = "公司项目文件共享服务器"
            shortcut.Save()
            logging.info(f"已创建快捷方式到启动目录: {shortcut_path}")
            return True

        # 若未安装pywin32，创建批处理文件作为备选方案
        except ImportError:
            logging.warning("未安装pywin32，将使用批处理文件启动")
            bat_path = os.path.join(startup_dir, "启动文件服务器.bat")
            with open(bat_path, "w") as f:
                f.write(f'@echo off\npython "{script_path}"')
            logging.info(f"已创建批处理到启动目录: {bat_path}")
            return True

    except Exception as e:
        logging.error(f"设置开机自启失败: {str(e)}")
        return False


# 检查并配置防火墙端口
def setup_firewall(port):
    """尝试通过命令行开放防火墙端口（需管理员权限）"""
    try:
        os.system(
            f'netsh advfirewall firewall add rule name="文件服务器端口{port}" dir=in action=allow protocol=TCP localport={port}')
        logging.info(f"已尝试开放防火墙端口 {port}")
    except Exception as e:
        logging.warning(f"防火墙配置失败，可能需要手动开放端口 {port}: {str(e)}")
        logging.warning(
            "手动配置方法：Windows防火墙 -> 高级设置 -> 入站规则 -> 新建规则 -> 端口 -> 输入端口号 -> 允许连接")


# 主函数：启动服务器
def start_server():
    """启动HTTP文件服务器，监听指定端口和目录"""
    # 确保共享目录存在
    SHARE_DIR = Path(r"F:\项目文件\项目文件\Erp_1126\数据集合").absolute()
    if not SHARE_DIR.exists():
        try:
            SHARE_DIR.mkdir(parents=True)
            logging.info(f"创建共享目录: {SHARE_DIR}")
        except Exception as e:
            logging.error(f"无法创建共享目录 {SHARE_DIR}: {str(e)}")
            sys.exit(1)

    # 切换到共享目录，确保HTTP服务器访问正确路径
    os.chdir(str(SHARE_DIR))

    # 配置开机自启
    script_path = os.path.abspath(__file__)
    startup_success = setup_startup(script_path)
    if startup_success:
        logging.info("开机自启功能已配置")
    else:
        logging.warning("开机自启配置失败，如需自动启动请手动将脚本添加到启动目录")

    # 配置防火墙（可选，需管理员权限）
    setup_firewall(SERVER_PORT)

    # 启动服务器
    try:
        server_address = (SERVER_HOST, SERVER_PORT)
        # 使用增强型处理器
        httpd = HTTPServer(server_address, EnhancedHandler)
        logging.info(f"服务器启动成功！")
        logging.info(f"访问地址: http://{SERVER_HOST}:{SERVER_PORT}")
        logging.info(f"共享目录: {SHARE_DIR}")
        httpd.serve_forever()
    except KeyboardInterrupt:
        httpd.shutdown()
        logging.info("服务器已手动停止")
    except Exception as e:
        logging.error(f"服务器启动失败: {str(e)}")
        sys.exit(1)


# 程序入口
if __name__ == "__main__":
    start_server()