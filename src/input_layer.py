import multiprocessing
import time
import numpy as np

class InputProcess(multiprocessing.Process):
    def __init__(self, pipe_conn):
        super().__init__()
        self.pipe_conn = pipe_conn

    def run(self):
        while True:
            dummy_frame = np.random.randint(0, 256, (480, 640, 3), dtype=np.uint8)
            self.pipe_conn.send(dummy_frame)
            print(f"[Input] Sent frame to Perception. Shape: {dummy_frame.shape}")
            time.sleep(0.1)  