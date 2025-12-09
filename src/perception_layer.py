import multiprocessing
import threading
import time
import redis
import random
import numpy as np


class PerceptionProcess(multiprocessing.Process):
    def __init__(self, pipe_conn):
        super().__init__()
        self.pipe_conn = pipe_conn
        self.redis_client = redis.StrictRedis(host='localhost', port=6379, decode_responses=True, db=0)
    def run(self):
        print("--- Perception Process Started ---")
        while True:
            if self.pipe_conn.poll(): # check if there is data to read
                frame = self.pipe_conn.recv()

                print(f"[Perception] Received frame. Shape: {frame.shape}")
                # Dummy processing: Randomly determine lane status and object detection
                lane_status = random.choice(['STRAIGHT', 'CURVE_LEFT', 'CURVE_RIGHT'])
                object_detected = random.choice(['NONE', 'STOP_SIGN', 'PEDESTRIAN', 'VEHICLE_FRONT'])

                # Store results in Redis
                self.redis_client.set('PERCEPTION:lane_status', lane_status)
                self.redis_client.set('PERCEPTION:object_detected', object_detected)
                print(f"[Perception] Lane Status: {lane_status}, Object Detected: {object_detected}")