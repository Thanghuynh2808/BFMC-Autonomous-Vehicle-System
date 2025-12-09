    # src/control_layer.py
import multiprocessing
import time
import redis
import random

REDIS_HOST = 'localhost'
REDIS_PORT = 6379

class ControlProcess(multiprocessing.Process):
    def __init__(self, pipe_conn):
        super().__init__()
        self.pipe_conn = pipe_conn
        self.redis_client = redis.StrictRedis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)
        self.current_state = 'LANE_KEEPING'
        self.target_speed = 25

    def run(self):
        while True:
            # 1. Read Perception Data from Redis
            lane_status = self.redis_client.get('PERCEPTION:lane_status')
            object_detected = self.redis_client.get('PERCEPTION:object_detected')
            
            # 2. Process FSM (Finite State Machine) logic
            steer_angle = 0
            
            if object_detected in ['STOP_SIGN', 'PEDESTRIAN']:
                self.current_state = 'STOP'
            elif object_detected == 'VEHICLE_FRONT':
                self.current_state = 'TAILING'
            else:
                self.current_state = 'LANE_KEEPING'

            # 3. Ra Quyết định (Action Planning)
            if self.current_state == 'STOP':
                self.target_speed = 0
                steer_angle = 0
            elif self.current_state == 'TAILING':
                self.target_speed = 10
                steer_angle = 0
            elif self.current_state == 'LANE_KEEPING':
                self.target_speed = 25
                # Giả lập góc lái dựa trên lane_status đọc được
                if lane_status == 'CURVE_LEFT':
                    steer_angle = -15
                elif lane_status == 'CURVE_RIGHT':
                    steer_angle = 15
                else:
                    steer_angle = 0
            
                    
            # 4. Send Command to Output Layer
            command = {'speed': self.target_speed, 'steer': steer_angle}
            self.pipe_conn.send(command)

            time.sleep(0.05) # Loop faster for timely response