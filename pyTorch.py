import torch 
import keyboard
import requests
import random as ran

""" 
This is a simple loop that that rappresents an agent that takes random data from a sensor. In this particular case we will 
use random data outputed by the sensor and then will be passed to the agent, that will do nothing in this case, then the actuator 
will receive the output from the agent and will decide what action to take based on the data received.

For my work I will consider a drone, in flight, with 3 main sensor: Motor temperature, Battery voltage and Vibration sensor.
To start I will generate random data for these sensors with normal values and after 20 iterations it will generate one random
data with abnormal values to see how the agent will behave in this case. For the moment i put only a control in the actuator
that misure the temperature and if it's greater than 70 it will activate the cooling system of the drone.

"""


url = "http://localhost:8080/api/v1/20yn6bginia1zxpnkhn6/telemetry"

#Class for the sensor
class sensor:

    def __init__(self):
        self.count = 0    

    # Method to get data from the sensor(in this case I take random data from 3 sensors at once)
    def get_data(self):

        self.count += 1
        vector = torch.empty(0)

        # range of normal values
        self.min_vals = torch.tensor([50.0, 14.0, 0.0])
        self.max_vals = torch.tensor([60.0, 16.8, 0.05])

        # if the count is greater than 20 we will start generating random data with normal value for the sensors

        if self.count < 20:

            # Generate a random vector with a value between min and max for each element wich rappresent a sensor reading standard values
            vector = self.min_vals + (self.max_vals - self.min_vals) * torch.rand(3)
        
        # in other case we will generate random data with abnormal values for the sensors and restart the count
        else:
           
            # reset of the count
            self.count = 0  

            vector = self.min_vals + (self.max_vals - self.min_vals) * torch.rand(3)

            # selection of the position to modify
            num_changes = ran.randint(1, 3)

            #index
            indices = ran.sample(range(3), num_changes)

            # Generate a random vector with abnormal values for one sensor or more
            vector[indices] = torch.rand(num_changes) * 100

        
        payload = {
            "motor_temperature": float(vector[0]),
            "battery_voltage": float(vector[1]),
            "vibration_sensor": float(vector[2])
        }
        requests.post(url, json=payload)

        return vector

        
    
#Class for the agent
class agent:

    def __init__(self):
        pass

    #Method to process the data received from the sensor(at the moment it will only print the data) 
    def process_data(self, data):
        print(f"Agent received data: Motor temperature={data[0]:.4f}, Battery voltage={data[1]:.4f}, Vibration sensor={data[2]:.4f}")
        

#Class for the actuator
class actuator:

    def __init__(self):
        pass

    def take_action(self, data):

        temp, pressure, vibration = data

        #in this case we are going to evaluate the temperature of the motor and if it is higher than 70 we will activate a Activate the cooling system
        if temp > 70:
            print('Activation of cooling system')
            
#Class for the drone that integrates sensor, agent and actuator
class drone:

    def __init__(self):
        self.sensor = sensor()
        self.agent = agent()
        self.actuator = actuator()

# Main loop that will make the path run when the user press the "enter" key
if __name__ == "__main__":

        drone_instance = drone()

        while True: 

            keyboard.wait('enter')  
                
            data = drone_instance.sensor.get_data()
            processed_data = drone_instance.agent.process_data(data)
            drone_instance.actuator.take_action(data)
            print("-----")