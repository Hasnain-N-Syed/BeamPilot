from beamngpy import BeamNGpy, Scenario, Vehicle
from beamngpy.sensors import IdealRadar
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

def get_radar_data(radar):
    readings = radar.poll()
    if not readings:
        print("No Data!")
        return None
    latest_key = (max(readings.keys()))
    detected_vehicle = readings[latest_key]['closestVehicles1']
    if detected_vehicle['vehicleID'] == 0:
        return print('No detected vehicle')

    return detected_vehicle

def is_in_path(lateral_distance, ego_width, target_width):
   return (ego_width + target_width) / 2 > abs(lateral_distance)

def calculate_relative_velocity(ego_velocity, target_velocity):
    return  target_velocity- ego_velocity

def calculate_closing_speed(relative_velocity):
    return -(relative_velocity)

def is_approaching(closing_speed):
    return closing_speed > 0.1

def monitor_relative_velocity(ego, target, radar, duration):
    start_time = time.monotonic()

    while time.monotonic() - start_time < duration:

        # Retrieve vehicle speeds in m/s
        ego_speed, _, _ = get_vehicle_data(ego)
        target_speed, _, _ = get_vehicle_data(target)

        # Retrieve latest radar measurement
        radar_data = get_radar_data(radar)

        if radar_data is None:
            print("No valid radar detection")

        else:
            # Extract radar measurements
            radar_relative_velocity = radar_data['relVelX']
            longitudinal_distance = radar_data['relDistX']

            # Calculate relative velocity independently
            relative_velocity = calculate_relative_velocity(
                ego_speed, target_speed
            )

            # Calculate closing speed and approach status
            closing_speed = calculate_closing_speed(relative_velocity)
            approaching = is_approaching(closing_speed)

            # Display comparison
            print(
                f"Ego speed: {ego_speed:.2f} m/s\n"
                f"Target speed: {target_speed:.2f} m/s\n"
                f"Calculated relative velocity: {relative_velocity:.2f} m/s\n"
                f"Radar relative velocity: {radar_relative_velocity:.2f} m/s\n"
                f"Closing speed: {closing_speed:.2f} m/s\n"
                f"Longitudinal distance: {longitudinal_distance:.2f} m\n"
                f"Approaching: {approaching}\n"
                f"Abs difference in vel: {abs(relative_velocity - radar_relative_velocity):.2f}"
                f"----------------------------------------"
            )

        time.sleep(0.1)

#Connection to game

bng = BeamNGpy('localhost', 25252, home=r'C:\Beamng\BeamNG.tech.v0.39.4.0')

scenario = Scenario('smallgrid', 'BeamPilot')

#Creating scenario & cars

vehicle = Vehicle('ego_vehicle', 'etk800', license='BeamPilot')
target_vehicle = Vehicle('target_vehicle', 'etk800', license='Target')


ego_position = (-717, 101, 0)
forward_direction = (-0.7071, -0.7071, 0)
sideways_direction = (0.7071, -0.7071, 0)
forwards_distance = 50
lateral_offset = 0

lateral_pos = calculate_target_position(ego_position, sideways_direction, lateral_offset)
target_position = calculate_target_position(lateral_pos, forward_direction, forwards_distance)
print(f"Requested lateral offset: {lateral_offset}")
print(f"Calculated target position: {target_position}")

scenario.add_vehicle(vehicle, (-717, 101, 0), (0, 0, 0.3826834, 0.9238795))
scenario.add_vehicle(target_vehicle, target_position, (0, 0, 0.3826834, 0.9238795))


#Loading game
bng.open()
print('Successfully connected to BeamNG.tech!\n')

scenario.make(bng)
bng.scenario.load(scenario)
bng.scenario.start()

radar = IdealRadar('front_radar',bng, vehicle )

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
monitor_relative_velocity(vehicle, target_vehicle, radar, 3)

print('\nBraking..\n')

brake_until_stopped(vehicle)


#Disconnecting
input("\nPress Enter to disconnect...")
radar.remove()
bng.close()

