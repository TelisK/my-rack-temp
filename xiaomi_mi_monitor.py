from lywsd03mmc import Lywsd03mmcClient


def read_data(device_mac_address):
    try:
        room = Lywsd03mmcClient(device_mac_address)
        room_data = room.data

        result = {
            'room_temperature': room_data.temperature,
            'room_humidity': room_data.humidity,
            'battery': room_data.battery
        }
        return result
    
    except Exception as e:
        
        return {f'Connection Error {e}'}
