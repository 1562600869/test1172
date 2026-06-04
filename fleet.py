from storage import load_data, save_data, car_exists, get_car


VALID_CAR_TYPES = {"轿车", "SUV", "MPV", "货车"}
VALID_FUEL_TYPES = {"汽油", "柴油", "纯电", "混动"}
VALID_MAINTAIN_TYPES = {"常规保养", "大修", "轮胎", "刹车", "其他"}


def add_car(plate, car_type, fuel_type, mileage):
    if car_type not in VALID_CAR_TYPES:
        return False, f"车型必须是: {', '.join(VALID_CAR_TYPES)}"
    if fuel_type not in VALID_FUEL_TYPES:
        return False, f"燃料类型必须是: {', '.join(VALID_FUEL_TYPES)}"
    if not isinstance(mileage, int) or mileage < 0:
        return False, "里程必须是非负整数"
    
    data = load_data()
    if plate in data["cars"]:
        return False, f"车辆 {plate} 已存在"
    
    data["cars"][plate] = {
        "plate": plate,
        "type": car_type,
        "fuel": fuel_type,
        "mileage": mileage
    }
    save_data(data)
    return True, f"车辆 {plate} 添加成功"


def add_trip(plate, date, driver, from_loc, to_loc, mileage_end):
    if not car_exists(plate):
        return False, f"车辆 {plate} 不存在"
    
    car = get_car(plate)
    if mileage_end <= car["mileage"]:
        return False, f"终止里程 {mileage_end} 必须大于当前里程 {car['mileage']}"
    
    distance = mileage_end - car["mileage"]
    data = load_data()
    data["trips"].append({
        "plate": plate,
        "date": date,
        "driver": driver,
        "from": from_loc,
        "to": to_loc,
        "mileage_start": car["mileage"],
        "mileage_end": mileage_end,
        "distance": distance
    })
    data["cars"][plate]["mileage"] = mileage_end
    save_data(data)
    return True, f"出行记录添加成功，行驶 {distance} 公里"


def add_fuel(plate, date, liters, cost):
    if not car_exists(plate):
        return False, f"车辆 {plate} 不存在"
    if not isinstance(cost, int) or cost < 0:
        return False, "加油费必须是非负整数（单位：分）"
    
    data = load_data()
    data["fuel_records"].append({
        "plate": plate,
        "date": date,
        "liters": liters,
        "cost": cost
    })
    save_data(data)
    return True, "加油记录添加成功"


def add_maintain(plate, date, maintain_type, cost):
    if not car_exists(plate):
        return False, f"车辆 {plate} 不存在"
    if maintain_type not in VALID_MAINTAIN_TYPES:
        return False, f"保养类型必须是: {', '.join(VALID_MAINTAIN_TYPES)}"
    if not isinstance(cost, int) or cost < 0:
        return False, "保养费必须是非负整数（单位：分）"
    
    data = load_data()
    data["maintain_records"].append({
        "plate": plate,
        "date": date,
        "type": maintain_type,
        "cost": cost
    })
    save_data(data)
    return True, "保养记录添加成功"


def get_car_report(plate):
    if not car_exists(plate):
        return None, f"车辆 {plate} 不存在"
    
    car = get_car(plate)
    data = load_data()
    
    total_distance = sum(t["distance"] for t in data["trips"] if t["plate"] == plate)
    total_fuel_cost = sum(f["cost"] for f in data["fuel_records"] if f["plate"] == plate)
    total_maintain_cost = sum(m["cost"] for m in data["maintain_records"] if m["plate"] == plate)
    
    return {
        "plate": plate,
        "type": car["type"],
        "fuel": car["fuel"],
        "current_mileage": car["mileage"],
        "total_distance": total_distance,
        "total_fuel_cost": total_fuel_cost,
        "total_maintain_cost": total_maintain_cost
    }, None


def get_monthly_report(month):
    data = load_data()
    
    trips = [t for t in data["trips"] if t["date"].startswith(month)]
    fuel_records = [f for f in data["fuel_records"] if f["date"].startswith(month)]
    maintain_records = [m for m in data["maintain_records"] if m["date"].startswith(month)]
    
    car_stats = {}
    
    for trip in trips:
        plate = trip["plate"]
        if plate not in car_stats:
            car_stats[plate] = {"trip_count": 0, "fuel_cost": 0, "maintain_cost": 0}
        car_stats[plate]["trip_count"] += 1
    
    for fuel in fuel_records:
        plate = fuel["plate"]
        if plate not in car_stats:
            car_stats[plate] = {"trip_count": 0, "fuel_cost": 0, "maintain_cost": 0}
        car_stats[plate]["fuel_cost"] += fuel["cost"]
    
    for maintain in maintain_records:
        plate = maintain["plate"]
        if plate not in car_stats:
            car_stats[plate] = {"trip_count": 0, "fuel_cost": 0, "maintain_cost": 0}
        car_stats[plate]["maintain_cost"] += maintain["cost"]
    
    return car_stats
