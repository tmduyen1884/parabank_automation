"""Chờ ParaBank sẵn sàng: trang chủ lên VÀ API đọc được dữ liệu mẫu (CSDL đã khởi tạo).

index.htm chuyển hướng sang initializeDB.htm để tạo dữ liệu mẫu; urllib tự đi theo chuyển hướng.
Dùng: python scripts/wait_for_parabank.py [base_url] [timeout_giay]
"""
import sys
import time
import urllib.request

base = (sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8080/parabank/").rstrip("/") + "/"
timeout = int(sys.argv[2]) if len(sys.argv) > 2 else 300


def ok(url: str, headers: dict | None = None) -> bool:
    try:
        request = urllib.request.Request(url, headers=headers or {})
        with urllib.request.urlopen(request, timeout=10) as response:
            return response.status == 200
    except Exception:
        return False


start = time.time()
while time.time() - start < timeout:
    if ok(base + "index.htm") and ok(base + "services/bank/login/john/demo", {"Accept": "application/json"}):
        print(f"ParaBank san sang sau {int(time.time() - start)}s tai {base}")
        time.sleep(10)
        sys.exit(0)
    time.sleep(5)

print(f"ParaBank khong len sau {timeout}s tai {base}")
sys.exit(1)
