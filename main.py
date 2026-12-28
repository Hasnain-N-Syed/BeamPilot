from beamngpy import BeamNGpy, Scenario, Vehicle
import time
import math


def calculate_speed(x,y,z):
    speed = math.sqrt(x**2 + y**2 + z**2)
    return speed

def get_vehicle_data(car):
    car.sensors.poll()
    vel = (car.sensors['state']['vel'])
    pos = (car.sensors['state']['pos'])
    direction = (car.sensors['state']['dir'])
    x, y, z = vel
    return calculate_speed(x, y, z), pos, direction

def convert_to_mph (speed):
    speed_mph = speed * 2.23694
    return speed_mph

def monitor_vehicle(car, duration):
    start_time = time.monotonic()
    while time.monotonic() - start_time < duration:
        speed, position, direction = get_vehicle_data(car)
        print(f'Speed:{convert_to_mph(speed):.2f}  | Position: {position} | Direction: {direction}')
        time.sleep(0.1)

def brake_until_stopped(car):
    threshold = 0.1
    car.control(throttle=0, brake=1)
    speed, position, direction = get_vehicle_data(car)
    while speed > threshold:
        speed, _, _ = get_vehicle_data(car)
        print(f'Speed: {convert_to_mph(speed):.2f} MPH')
        time.sleep(0.1)
    car.control(throttle = 0, brake = 0, parkingbrake = 1)
    print("Vehicle has stopped!\n")
    car.control(gear=1)

def calculate_target_position(position, direction, distance):
    ego_pos_x, ego_pos_y, ego_pos_z = position
    ego_dir_x, ego_dir_y, ego_dir_z = direction
    x_target = ego_pos_x + (ego_dir_x * distance)
    y_target = ego_pos_y + (ego_dir_y * distance)
    z_target = ego_pos_z + (ego_dir_z * distance)

    return x_target, y_target, z_target

def calculate_distance(position1, position2):
    x, y, z = position1
    x2, y2, z2 = position2
    distance_between = math.sqrt((x-x2)**2 + (y-y2)**2 + (z-z2)**2)
    return distance_between

def monitor_distance(ego, target, duration):
    start_time = time.monotonic()
    while time.monotonic() - start_time < duration:
        current_ego_speed, current_ego_pos, _ = get_vehicle_data(ego)
        _, current_target_pos, _ = get_vehicle_data(target)
        distance = calculate_distance(current_ego_pos, current_target_pos)
        print(f'Speed: {convert_to_mph(current_ego_speed):.2f} | Distance: {distance:.2f}m')
        time.sleep(0.1)


#Connection to game

bng = BeamNGpy('localhost', 25252, home=r'C:\Beamng\BeamNG.tech.v0.39.4.0')

scenario = Scenario('smallgrid', 'BeamPilot')

#Creating scenario & cars

vehicle = Vehicle('ego_vehicle', 'etk800', license='BeamPilot')
target_vehicle = Vehicle('target_vehicle', 'etk800', license='Target')

target_position = calculate_target_position((-717, 101, 0),(-0.7071, -0.7071, 0),50)

scenario.add_vehicle(vehicle, (-717, 101, 0), (0, 0, 0.3826834, 0.9238795))
scenario.add_vehicle(target_vehicle, target_position, (0, 0, 0.3826834, 0.9238795))

#Loading game
bng.open()
print('Successfully connected to BeamNG.tech!\n')

scenario.make(bng)
bng.scenario.load(scenario)
bng.scenario.start()

#Ego vehicle settings
vehicle.set_shift_mode("realistic_manual")
vehicle.control(parkingbrake=1)
target_vehicle.control(parkingbrake=1)
vehicle.control(gear=1)

print("Vehicle successfully spawned!\n")

print("Waiting for vehicle to settle..\n")

time.sleep(3)

#Moving Ego Vehicle

print('\nAccelerating..\n')

vehicle.control(gear=2, parkingbrake=0)
vehicle.control(throttle=0.5, brake=0)
monitor_distance(vehicle, target_vehicle, 3)

print('\nBraking..\n')

brake_until_stopped(vehicle)

#Calculating final distance

_, current_ego_pos,_ = get_vehicle_data(vehicle)
_, current_target_pos, _ = get_vehicle_data(target_vehicle)
distance_after_stopping = calculate_distance(current_ego_pos, current_target_pos)

print(f'Final distance {distance_after_stopping:.2f}m')

#Disconnecting
input("\nPress Enter to disconnect...")
bng.close()

