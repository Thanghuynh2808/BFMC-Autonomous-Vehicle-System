import multiprocessing
import time

class OutputProcess(multiprocessing.Process):
    def __init__(self, pipe_conn):
        super().__init__()
        self.pipe_conn = pipe_conn

    def run(self):
        while True:
            if self.pipe_conn.poll(timeout=1):
                control_command = self.pipe_conn.recv()
                print(f"[Output] Received control command: {control_command}")
            else:
                print("[Output] Waiting for control commands...")
            time.sleep(0.01)