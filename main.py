import sys
import re
import argparse
from fleet import (
    add_car, add_trip, add_fuel, add_maintain,
    get_car_report, get_monthly_report,
    VALID_CAR_TYPES, VALID_FUEL_TYPES, VALID_MAINTAIN_TYPES
)
from storage import get_car, car_exists


def print_help():
    help_text = """公务车管理系统

命令格式:
  python main.py add-car <车牌号> --type <车型> --fuel <燃料类型> --mileage <里程>
  python main.py trip <车牌号> --date <日期> --driver <司机> --from <出发地> --to <目的地> --mileage-end <终止里程>
  python main.py fuel <车牌号> --date <日期> --liters <升数> --cost <费用(分)>
  python main.py maintain <车牌号> --date <日期> --type <保养类型> --cost <费用(分)>
  python main.py car-report <车牌号>
  python main.py monthly --month <年月>

选项说明:
  --type        车型: 轿车/SUV/MPV/货车
  --fuel        燃料: 汽油/柴油/纯电/混动
  --mileage     当前里程(整数公里)
  --date        日期: YYYY-MM-DD
  --driver      司机姓名
  --from        出发地
  --to          目的地
  --mileage-end 终止里程(必须大于当前里程)
  --liters      加油升数
  --cost        费用(整数分)
  --month       月份: YYYY-MM
"""
    print(help_text)


def parse_args():
    if len(sys.argv) < 2:
        print_help()
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "add-car":
        parser = argparse.ArgumentParser()
        parser.add_argument("plate", help="车牌号")
        parser.add_argument("--type", required=True, help=f"车型: {', '.join(VALID_CAR_TYPES)}")
        parser.add_argument("--fuel", required=True, help=f"燃料类型: {', '.join(VALID_FUEL_TYPES)}")
        parser.add_argument("--mileage", required=True, type=int, help="当前里程(整数公里)")
        args = parser.parse_args(sys.argv[2:])
        return "add-car", args
    
    elif command == "trip":
        parser = argparse.ArgumentParser()
        parser.add_argument("plate", help="车牌号")
        parser.add_argument("--date", required=True, help="日期 (YYYY-MM-DD)")
        parser.add_argument("--driver", required=True, help="司机姓名")
        parser.add_argument("--from", required=True, dest="from_loc", help="出发地")
        parser.add_argument("--to", required=True, help="目的地")
        parser.add_argument("--mileage-end", required=True, type=int, help="终止里程")
        args = parser.parse_args(sys.argv[2:])
        return "trip", args
    
    elif command == "fuel":
        parser = argparse.ArgumentParser()
        parser.add_argument("plate", help="车牌号")
        parser.add_argument("--date", required=True, help="日期 (YYYY-MM-DD)")
        parser.add_argument("--liters", required=True, type=float, help="加油升数")
        parser.add_argument("--cost", required=True, type=int, help="加油费(整数分)")
        args = parser.parse_args(sys.argv[2:])
        return "fuel", args
    
    elif command == "maintain":
        parser = argparse.ArgumentParser()
        parser.add_argument("plate", help="车牌号")
        parser.add_argument("--date", required=True, help="日期 (YYYY-MM-DD)")
        parser.add_argument("--type", required=True, help=f"保养类型: {', '.join(VALID_MAINTAIN_TYPES)}")
        parser.add_argument("--cost", required=True, type=int, help="保养费(整数分)")
        args = parser.parse_args(sys.argv[2:])
        return "maintain", args
    
    elif command == "car-report":
        parser = argparse.ArgumentParser()
        parser.add_argument("plate", help="车牌号")
        args = parser.parse_args(sys.argv[2:])
        return "car-report", args
    
    elif command == "monthly":
        parser = argparse.ArgumentParser()
        parser.add_argument("--month", required=True, help="月份 (YYYY-MM)")
        args = parser.parse_args(sys.argv[2:])
        return "monthly", args
    
    else:
        print(f"未知命令: {command}")
        print_help()
        sys.exit(1)


def validate_month_format(month):
    pattern = r'^\d{4}-\d{2}$'
    if not re.match(pattern, month):
        print(f"错误: 月份格式不正确，应为 YYYY-MM，如 2024-03")
        sys.exit(1)


def main():
    command, args = parse_args()
    
    if command == "add-car":
        if args.type not in VALID_CAR_TYPES:
            print(f"错误: 车型必须是: {', '.join(VALID_CAR_TYPES)}")
            sys.exit(1)
        if args.fuel not in VALID_FUEL_TYPES:
            print(f"错误: 燃料类型必须是: {', '.join(VALID_FUEL_TYPES)}")
            sys.exit(1)
        success, msg = add_car(args.plate, args.type, args.fuel, args.mileage)
        print(msg)
    
    elif command == "trip":
        if not car_exists(args.plate):
            print(f"错误: 车辆 {args.plate} 不存在")
            sys.exit(1)
        car = get_car(args.plate)
        if args.mileage_end <= car["mileage"]:
            print(f"错误: 终止里程 {args.mileage_end} 必须大于当前里程 {car['mileage']}")
            sys.exit(1)
        success, msg = add_trip(args.plate, args.date, args.driver, args.from_loc, args.to, args.mileage_end)
        print(msg)
    
    elif command == "fuel":
        success, msg = add_fuel(args.plate, args.date, args.liters, args.cost)
        print(msg)
    
    elif command == "maintain":
        if args.type not in VALID_MAINTAIN_TYPES:
            print(f"错误: 保养类型必须是: {', '.join(VALID_MAINTAIN_TYPES)}")
            sys.exit(1)
        success, msg = add_maintain(args.plate, args.date, args.type, args.cost)
        print(msg)
    
    elif command == "car-report":
        report, err = get_car_report(args.plate)
        if err:
            print(err)
            return
        print(f"车辆报告: {report['plate']}")
        print(f"  车型: {report['type']}")
        print(f"  燃料类型: {report['fuel']}")
        print(f"  当前里程: {report['current_mileage']} 公里")
        print(f"  总行驶里程: {report['total_distance']} 公里")
        print(f"  总油费: {report['total_fuel_cost'] / 100:.2f} 元")
        print(f"  总保养费: {report['total_maintain_cost'] / 100:.2f} 元")
    
    elif command == "monthly":
        validate_month_format(args.month)
        stats = get_monthly_report(args.month)
        if not stats:
            print(f"{args.month} 月无记录")
            return
        print(f"{args.month} 月统计报告")
        print("-" * 50)
        for plate, data in sorted(stats.items()):
            total_cost = (data['fuel_cost'] + data['maintain_cost']) / 100
            print(f"车辆 {plate}:")
            print(f"  出行次数: {data['trip_count']} 次")
            print(f"  油费: {data['fuel_cost'] / 100:.2f} 元")
            print(f"  保养费: {data['maintain_cost'] / 100:.2f} 元")
            print(f"  总费用: {total_cost:.2f} 元")
            print()


if __name__ == "__main__":
    main()
