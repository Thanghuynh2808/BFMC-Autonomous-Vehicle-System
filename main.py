import multiprocessing
import time
from src.input_layer import InputProcess
from src.perception_layer import PerceptionProcess
from src.control_layer import ControlProcess
from src.output_layer import OutputProcess

def main():
    print("--- Starting BFMC Software Architecture on Jetson Orin Nano ---")
    
    
    perception_read, input_write = multiprocessing.Pipe(duplex=False) 
    
    
    output_read, control_write = multiprocessing.Pipe(duplex=False) 
    
    p_input = InputProcess(pipe_conn=input_write)
    
    p_perception = PerceptionProcess(pipe_conn=perception_read)
    
    
    p_control = ControlProcess(pipe_conn=control_write)
    
    p_output = OutputProcess(pipe_conn=output_read)

    processes = [p_input, p_perception, p_control, p_output]
    
    for p in processes:
        p.start()
        
    print("All processes started successfully. Press Ctrl+C to stop.")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nStopping all processes...")
        for p in processes:
            p.terminate()
        for p in processes:
            p.join()
        print("All processes stopped. Shutdown complete.")

if __name__ == "__main__":
    main()